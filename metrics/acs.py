def compute_autocorrelation(data: list[float], max_lag: int):

  size = max_lag + 1
  n = len(data)

  if n < size:
    raise ValueError('f"Servono almeno {size} osservazioni, ricevute {n}."')

  sum = 0.0  # sums x[i]                     */
  hold = []  # K + 1 most recent data points */
  p = 0  # points to the head of 'hold'  */
  cosum = [0.0] * size  # cosum[j] sums x[i] * x[i+j]   */

  for i in range(size):  # initialize the hold array */
    x = data[i]  # the first K + 1 data values    */
    sum += x
    hold.append(x)


  for i in range(size, n):
    for j in range(size):
      cosum[j] += hold[p] * hold[(p + j) % size]
    x = data[i]
    sum += x
    hold[p] = x
    p = (p + 1) % size


  for _ in range(size):  # empty the circular array */
    for j in range(0, size):
      cosum[j] += hold[p] * hold[(p + j) % size]
    hold[p] = 0.0
    p = (p + 1) % size


  mean = sum / n
  for j in range(0, size):
    cosum[j] = (cosum[j] / (n - j)) - (mean * mean)

  r = [cosum[j] / cosum[0] for j in range(size)]

  return r