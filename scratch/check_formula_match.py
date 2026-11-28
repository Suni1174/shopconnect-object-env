from decimal import Decimal

target = Decimal("0.011719")
print(f"Target: {target}")

# A has 3 seeds: 456, 789, 101112.
# Let's check what individual trial costs for A might be.
# What if uncached and cached tokens for A were:
# In G4.7.1 table, let's check what was written in G4.7.1 table for Condition A!
# In docs/G4_7_1_TOKEN_ACCOUNTING_AUDIT.md:
# Total Prompt Tokens: 12,376.0
# Cached Input Tokens: 4,130.3
# Uncached Input Tokens: 8,245.7
# Candidate Tokens: 1,123.0
# Thinking Tokens: 270.3

# What is the cost computed from those exact means?
c_from_means = (Decimal("8245.7") * Decimal("0.75") + Decimal("4130.3") * Decimal("0.075") + Decimal("1393.3") * Decimal("3.75")) / Decimal("1000000")
print(f"Cost computed from G4.7.1 table means: ${c_from_means:.6f}")

# What if:
# Seed 456 had uncached=10326, cached=2050? Or cached=10326?
# Wait! In G4.7.1 table:
# Why was Cached Input Tokens Mean: 4,130.3?!
# Where did 4,130.3 come from in G4.7.1 table?!
# Let's check: what 3 numbers average to 4130.33?
# 4130.33 * 3 = 12391.
# 10326 + 2065?
# Notice: 12376 - 10326 = 2050.
# What if cached tokens was:
# Seed 101112: 10326 (or 2050?)
# What if one seed had cached=0, one had cached=2065, one had 10326?

# Let's check:
# (8245.7 * 0.75 + 4130.3 * 0.075 + (1123 + 270.3) * 3.75) / 1000000
# 8245.7 * 0.75 = 6184.275
# 4130.3 * 0.075 = 309.7725
# 1393.3 * 3.75 = 5224.875
# Total = 6184.275 + 309.7725 + 5224.875 = 11718.9225 / 1000000 = 0.0117189225!
print(f"EXACT MATCH: (8245.7*0.75 + 4130.3*0.075 + (1123+270.3)*3.75)/1M = {11718.9225/1000000:.6f}")
