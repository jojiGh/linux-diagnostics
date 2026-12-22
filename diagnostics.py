import platform  # Module for accessing underlying platform’s data, such as hardware, operating system, and interpreter version information
import shutil  # Module for high-level file operations, including copying and removal of files and directories, as well as disk usage statistics

# These are default resource utilization thresholds, expressed as percentages.
# Centralized configuration allows thresholds to be adjusted independently of the diagnostic logic.
# These are general diagnostic indicators for testing purposes.
THRESHOLDS = {
    "ram":  {"warning": 80, "critical": 95},
    "swap": {"warning": 70, "critical": 90},
    "disk": {"warning": 85, "critical": 95}
}

# ANSI escape sequences for color-coded terminal output.
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"

# Resetting terminal formatting after displaying the status.
RESET = "\033[0m"

def main():
    """Collects and displays system diagnostics."""

    sys_info = get_system_info()

    print(f"{BLUE}=== LINUX SYSTEM DIAGNOSTICS ==={RESET}")

    print_system_info(sys_info)

    print(f"\n{BLUE}=== RESOURCE DIAGNOSTICS ==={RESET}")

    # Handle memory and disk diagnostics independently so that a failure
    # in one does not prevent the other from executing.
    try:
        mem_info = get_memory_info()
        mem_usage = calculate_memory_usage(mem_info)

        print_resource_status(
            "ram", mem_usage["memory_usage_percentage"]
        )

        print_resource_status(
            "swap", mem_usage["swap_usage_percentage"]
        )
    except (OSError, ValueError) as error:
        print(f"{RED}Memory diagnostics failed: {error}{RESET}")

    try:
        disk_info = get_disk_info()

        print_resource_status(
            "disk", disk_info["disk_usage"]
        )
    except (OSError, ValueError) as error:
        print(f"{RED}Disk diagnostics failed: {error}{RESET}")


def get_system_info():
    """Retrieves basic system information."""

    return {
        "platform": platform.platform(),
        "processor": platform.processor() or "Unknown Processor",  # platform.processor() may return an empty string on some systems. Providing a fallback to avoid displaying an empty field.
        "architecture": platform.machine(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version()
    }


def print_system_info(info):
    """Displays collected system information."""

    print(f"{BLUE}\n=== SYSTEM INFORMATION ==={RESET}")

    for key, value in info.items():
        print(f"{key.capitalize()}: {value}")

# Accept an alternative file path to allow testing with simulated
# memory information without modifying actual system files.
def get_memory_info(path="/proc/meminfo"):
    """Retrieves memory information in kB."""

    memory = {}

    # Only collecting the fields relevant to RAM and swap diagnostics.
    required_keys = {
        "MemTotal",
        # "MemFree",
        "MemAvailable",
        "SwapTotal",
        "SwapFree"
    }

    # Linux exposes memory statistics through the /proc virtual filesystem.
    with open(path, "r") as file:
        for line in file:
            parts = line.split()

            # Skip empty lines to avoid accessing an invalid list index.
            if not parts:
                continue
            
            key = parts[0].rstrip(":")

            if key in required_keys:
                # Validate that each required field contains a value before accessing it.
                if len(parts) < 2:
                    raise ValueError(f"{key} has no value")
                
                value = int(parts[1])  # Convert the value to an integer
                memory[key] = value  

    # Use set difference to identify required fields missing from the collected data.
    missing_keys = required_keys - memory.keys()

    # A nonempty set indicates that one or more required fields are missing.
    # Sort and join the missing keys to produce a consistent, readable error message.
    if missing_keys:
        fields = ", ".join(sorted(missing_keys))
        raise ValueError(f"missing required fields: {fields}")

    return memory


def calculate_memory_usage(memory):
    """Calculates physical and swap memory utilization."""

    value_error = "memory calculation failed: "

    # Validate memory values before performing calculations to prevent
    # division by zero and logically incorrect utilization results.
    
    if not (0 < memory["MemTotal"]):
        raise ValueError(f"{value_error}total memory must be greater than zero")

    if not (0 <= memory["MemAvailable"] <= memory["MemTotal"]):
        raise ValueError(f"{value_error}available memory cannot be negative or greater than total memory")

    if not (0 <= memory["SwapTotal"]):
        raise ValueError(f"{value_error}total swap memory cannot be negative")

    if not (0 <= memory["SwapFree"] <= memory["SwapTotal"]):
        raise ValueError(f"{value_error}free swap memory cannot be negative or greater than total swap memory")


    # Using MemAvailable instead of MemFree because
    # Linux uses otherwise unused RAM for reclaimable caches and buffers
    # This provides a more representative estimate of memory usage.
    used_memory = memory["MemTotal"] - memory["MemAvailable"] 
    memory_usage_percentage = (used_memory / memory["MemTotal"]) * 100

    used_swap = memory["SwapTotal"] - memory["SwapFree"]
    # Some systems might have no swap configured
    # Checking SwapTotal before dividing to avoid division by zero.
    swap_usage_percentage = (used_swap / memory["SwapTotal"]) * 100 if memory["SwapTotal"] > 0 else 0

    return {
        "used_memory": used_memory,
        "memory_usage_percentage": memory_usage_percentage,
        "used_swap": used_swap,
        "swap_usage_percentage": swap_usage_percentage
    }

def get_disk_info(path="/"):
    """Retrieves disk capacity in GiB and utilization as a percentage."""

    disk = shutil.disk_usage(path)

    # shutil.disk_usage() returns values in bytes. Converting them to GiB for readability.
    gib = 1024 ** 3
    
    total_gib = disk.total / gib
    used_gib = disk.used / gib
    free_gib = disk.free / gib
    usage_percentage = used_gib / total_gib * 100

    return {
        "total": total_gib,
        "used": used_gib,
        "free": free_gib,
        "disk_usage": usage_percentage
    }


def check_usage(usage, warning_threshold, critical_threshold):
    """Evaluates resource utilization against given thresholds."""

    # Evaluating the critical threshold first, as critical utilization also satisfies the warning condition.
    if usage >= critical_threshold:
        return "CRITICAL"
    elif usage >= warning_threshold:
        return "WARNING"
    else:
        return "OK"


def print_resource_status(resource, usage):
    """Displays resource utilization with a color-coded status."""

    status = check_usage(
        usage,
        THRESHOLDS[resource]["warning"],
        THRESHOLDS[resource]["critical"]
    )

    def color_coding(status):

        if status == "CRITICAL":
            return RED
        elif status == "WARNING":
            return YELLOW
        else:
            return GREEN

    left_text = f"{resource.upper()} Usage: {usage:.2f} %"
    plain_status = f"[{status}]"

    terminal_width = shutil.get_terminal_size().columns  # Using the current terminal width to right-align the status.
    # Calculating padding using the uncolored status because ANSI escape sequences do not occupy visible terminal space
    # Ensuring at least one separating space in narrow terminals.
    padding = max(1, terminal_width - len(left_text) - len(plain_status)) 

    print(f"{left_text}{' ' * padding}{color_coding(status)}{plain_status}{RESET}")

# Run diagnostics only when the script is executed directly
# Allowing functions to be imported independently for automated testing
if __name__ == "__main__":
    main()