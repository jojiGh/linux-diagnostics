import platform # module for accessing underlying platform’s data, such as hardware, operating system, and interpreter version information
import shutil #module for high-level file operations, including copying and removal of files and directories, as well as disk usage statistics

def get_system_info():
    """Retrieves basic system information."""

    return {
        "platform": platform.platform(),
        "processor": platform.processor() or "Unknown Processor",
        "architecture": platform.machine(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version()
    }

def get_memory_info():
    """Retrieves memory information."""

    memory = {}

    required_keys = {
        "MemTotal",
        "MemFree",
        "MemAvailable",
        "SwapTotal",
        "SwapFree"
    }

    with open("/proc/meminfo", "r") as file:
        for line in file:
            parts = line.split()
            key = parts[0].rstrip(":")
            if key in required_keys:
                value = int(parts[1])  # Convert the value to an integer
                memory[key] = value
    return memory

# sys_info = get_system_info()


# for key, value in mem_info.items():
#     print(f"{key}: {value} kB")

def calculate_memory_usage(memory):
    """Calculates physical and swap memory utilization."""

    used_memory = memory["MemTotal"] - memory["MemAvailable"]
    memory_usage_percentage = (used_memory / memory["MemTotal"]) * 100

    used_swap = memory["SwapTotal"] - memory["SwapFree"]
    swap_usage_percentage = (used_swap / memory["SwapTotal"]) * 100 if memory["SwapTotal"] > 0 else 0

    return {
        "used_memory": used_memory,
        "memory_usage_percentage": memory_usage_percentage,
        "used_swap": used_swap,
        "swap_usage_percentage": swap_usage_percentage
    }

mem_info = get_memory_info()
mem_usage = calculate_memory_usage(mem_info)

# print(f"Memory Usage: {mem_usage['used_memory']} kB ({mem_usage['memory_usage_percentage']:.2f}%)")

# test_memory = {
#     "MemTotal": 4000,
#     "MemAvailable": 1000,
#     "SwapTotal": 0,
#     "SwapFree": 0
# }

# test_result = calculate_memory_usage(test_memory)

# print(test_result)

# disk = shutil.disk_usage("/")  # Get disk usage statistics for the root directory
# total_gib = disk.total / (1024 ** 3)  # Convert total disk space to GiB
# print(total_gib)

def get_disk_info(path="/"):
    """Retrieves disk usage information."""

    disk = shutil.disk_usage(path)

    gib = 1024 ** 3
    
    total_gib = disk.total / gib
    used_gib = disk.used / gib
    free_gib = disk.free / gib
    usage_percentage = used_gib / total_gib * 100

    return {
        "total": total_gib,
        "used": used_gib,
        "free": free_gib,
        "disk usage": usage_percentage
    }

# for key, value in get_disk_info().items():
#     print(f"{key.capitalize()}: {value:.2f} {'%' if key == 'usage' else 'GiB'}")

THRESHOLDS = {
    "ram":  {"warning": 80, "critical": 95},
    "swap": {"warning": 70, "critical": 90},
    "disk": {"warning": 85, "critical": 95}
}

def check_usage(usage, warning_threshold, critical_threshold):
    """Evaluates resource utilization against given thresholds."""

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
        RED = "\033[91m"
        GREEN = "\033[92m"
        YELLOW = "\033[93m"

        if status == "CRITICAL":
            return RED
        elif status == "WARNING":
            return YELLOW
        else:
            return GREEN

    RESET = "\033[0m"

    left_text = f"{resource.upper()} Usage: {usage:.2f} %"
    plain_status = f"[{status}]"

    terminal_width = shutil.get_terminal_size().columns
    padding = max(1, terminal_width - len(left_text) - len(plain_status))

    print(f"{left_text}{' ' * padding}{color_coding(status)}{plain_status}{RESET}")

disk_info = get_disk_info()

print_resource_status("ram", mem_usage["memory_usage_percentage"])
print_resource_status("swap", mem_usage["swap_usage_percentage"])
print_resource_status("disk", disk_info["disk usage"])