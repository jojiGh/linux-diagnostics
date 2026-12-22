import pytest

from diagnostics import check_usage
from diagnostics import calculate_memory_usage
from diagnostics import get_memory_info


# Verify resource status classification at and around utilization thresholds.
# Include minimum and maximum valid utilization values.
@pytest.mark.parametrize("usage, warning_threshold, critical_threshold, expected", [
    (0, 80, 90, "OK"),
    (79, 80, 90, "OK"),
    (80, 80, 90, "WARNING"),
    (89, 80, 90, "WARNING"),
    (90, 80, 90, "CRITICAL"),
    (100, 80, 90, "CRITICAL"),
    (81, 80, 90, "WARNING"),
    (91, 80, 90, "CRITICAL")
])


def test_check_usage(usage, warning_threshold, critical_threshold, expected):
    assert check_usage(usage, warning_threshold, critical_threshold) == expected


# Verify RAM and swap calculations across different utilization scenarios,
# including fully utilized memory, unused memory, and unconfigured swap.
@pytest.mark.parametrize("mem_total, mem_available, swap_total, swap_free, expected_used_memory, expected_memory_percentage, expected_used_swap, expected_swap_percentage", [
    (8000, 2000, 2000, 1000, 6000, 75.0, 1000, 50.0),
    (8000, 4000, 1000, 100, 4000, 50.0, 900, 90.0),
    (8000, 8000, 2000, 2000, 0, 0.0, 0, 0.0),
    (8000, 0, 2000, 0, 8000, 100.0, 2000, 100.0),
    (8000, 4000, 0, 0, 4000, 50.0, 0, 0.0)
])


def test_calculate_memory_usage(mem_total, mem_available, swap_total, swap_free, expected_used_memory, expected_memory_percentage, expected_used_swap, expected_swap_percentage):

    # Construct the input dictionary from parameterized test values.
    memory = {
        "MemTotal": mem_total,
        # "MemFree": 1000,
        "MemAvailable": mem_available,
        "SwapTotal": swap_total,
        "SwapFree": swap_free
    }

    # Define independently calculated expected results.
    expected = {
        "used_memory": expected_used_memory,
        "memory_usage_percentage": expected_memory_percentage,
        "used_swap": expected_used_swap,
        "swap_usage_percentage": expected_swap_percentage
    }
    
    assert calculate_memory_usage(memory) == expected


# Verify that invalid memory values raise the expected exceptions.
# Check both the exception type and its message.
@pytest.mark.parametrize("mem_total, mem_available, swap_total, swap_free, expected_error", [
    (0, 4000, 2000, 1000, "total memory must be greater than zero"),
    (-8000, 4000, 2000, 1000, "total memory must be greater than zero"),
    (8000, -4000, 2000, 1000, "available memory cannot be negative or greater than total memory"),
    (8000, 9000, 2000, 1000, "available memory cannot be negative or greater than total memory"),
    (8000, 4000, -2000, 1000, "total swap memory cannot be negative"),
    (8000, 4000, 2000, -500, "free swap memory cannot be negative or greater than total swap memory"),
    (8000, 4000, 2000, 3000, "free swap memory cannot be negative or greater than total swap memory")
])

def test_invalid_memory_usage(mem_total, mem_available, swap_total, swap_free, expected_error):

    memory = {
        "MemTotal": mem_total,
        # "MemFree": 1000,
        "MemAvailable": mem_available,
        "SwapTotal": swap_total,
        "SwapFree": swap_free
    }

    with pytest.raises(ValueError, match=expected_error):
        calculate_memory_usage(memory)


# Test memory data parsing using a simulated meminfo file.
# Use pytest's tmp_path fixture to avoid accessing actual system files.
def test_get_memory_info(tmp_path):

    memory = {
        "MemTotal": 8000,
        # "MemFree": 1000,
        "MemAvailable": 4000,
        "SwapTotal": 2000,
        "SwapFree": 1000
    }
        
    file_path = tmp_path / "meminfo"
    file_path.write_text("MemTotal:       8000 kB\nMemAvailable:   4000 kB\nSwapTotal:      2000 kB\nSwapFree:       1000 kB")

    assert get_memory_info(file_path) == memory