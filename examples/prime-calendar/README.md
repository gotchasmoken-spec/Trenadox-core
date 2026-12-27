# Prime calendar experiment

[Open the free calendar](https://trenadox-rsd.jazzymerit6.chatgpt.site/calendar) · [Try the clock](https://trenadox-rsd.jazzymerit6.chatgpt.site/clock.html) · [Test the predictor](https://trenadox-rsd.jazzymerit6.chatgpt.site/predictor.html)

Why does the calendar highlight January 15, 2027? Count one integer per calendar day from December 12, 2012, starting at zero. December 27, 2026 lands on 5,128. Every integer from there through 5,146 is composite. The next prime is 5,147.

## Check it with Python 3.8 or later

```python
from datetime import date, timedelta
from math import isqrt

def prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))

origin = date(2012, 12, 12)
start = (date(2026, 12, 27) - origin).days
n = start
while not prime(n):
    n += 1
print(n, origin + timedelta(days=n), n - start)
# 5147 2027-01-15 19
```

Those 19 days measure the wait from the selected date. To measure the full prime gap, start at the previous prime. Change the date in the example and compare your result with the calendar.

The choice of origin is a convention. These dates describe integer sequences and carry no predictive claim about events in the world.

## Explore further

- [Research note and verification code on Zenodo](https://doi.org/10.5281/zenodo.25687364) compare six sieve cutoffs across 664,576 gaps.
- [Prime Clock Pro](https://trenadox-rsd.jazzymerit6.chatgpt.site/prime) adds a rolling year of dates, filters, comparisons with the previous 365 days and calendar reminder downloads. USD 9.99 per month until canceled. The example above and basic calendar are free.

Michael Edward Hamersly · Trenadox
