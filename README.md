# tempconv-cli

Tiny temperature converter for Celsius, Fahrenheit, and Kelvin. Stdlib only.

    python -m tempconv 21C --to F
    # 69.8F

Batch mode reads one temperature per line, skips blanks and `#` comments,
and writes one result per input line:

    python -m tempconv --file temps.txt --to K --output converted.txt

Tests:

    python -m unittest discover -s tests
