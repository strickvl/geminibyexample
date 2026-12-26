# Install the Google GenAI SDK and Rich for terminal formatting
$ uv pip install google-genai rich

# Run the script (requires a local `circuit_board.jpg` for Part 2)
$ uv run code-execution.py
╭────────────────────────────── Code ──────────────────────────────╮
│  1 def is_prime(n: int) -> bool:                                 │
│  2     if n < 2:                                                 │
│  3         return False                                          │
│  4     return all(n % i != 0 for i in range(2, int(n**0.5) + 1)) │
│  5                                                               │
│  6 primes = []                                                   │
│  7 candidate = 2                                                 │
│  8 while len(primes) < 50:                                       │
│  9     if is_prime(candidate):                                   │
│ 10         primes.append(candidate)                              │
│ 11     candidate += 1                                            │
│ 12                                                               │
│ 13 print(f"count={len(primes)}, sum={sum(primes)}")              │
╰──────────────────────────────────────────────────────────────────╯
╭───────────────────────────── Output ─────────────────────────────╮
│ count=50, sum=5117                                               │
╰──────────────────────────────────────────────────────────────────╯
The sum of the first 50 prime numbers is **5,117**.
╭───────────────────────── Agentic Vision ─────────────────────────╮
│ After cropping and enlarging the bottom-right label, the serial  │
│ number reads **SN-4829-REV3**.                                   │
╰──────────────────────────────────────────────────────────────────╯
