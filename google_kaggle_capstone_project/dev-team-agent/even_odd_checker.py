def is_even_or_odd(number: int) -> str:
    """
    Checks if a number is even or odd.

    Args:
        number: An integer.

    Returns:
        "Even" if the number is even, "Odd" if the number is odd.
    """
    if number % 2 == 0:
        return "Even"
    else:
        return "Odd"

if __name__ == '__main__':
    # Example usage:
    print(f"10 is {is_even_or_odd(10)}")
    print(f"7 is {is_even_or_odd(7)}")
    print(f"0 is {is_even_or_odd(0)}")
    print(f"-4 is {is_even_or_odd(-4)}")
    print(f"-3 is {is_even_or_odd(-3)}")
