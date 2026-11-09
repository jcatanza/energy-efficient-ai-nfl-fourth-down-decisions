import sys
import pyreadr

res = pyreadr.read_r(sys.argv[1])
df = list(res.values())[0]
print("rows, cols:", df.shape)
print("columns:", list(df.columns))
print(df.head(3).to_string())
