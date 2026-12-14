-- hoard.lua (guest) -- precomputes every value it might ever need
local tbl = {}
for i = 1, 2000000 do tbl[i] = i % 256 end
function frame(t, out)
  for i = 1, N do out[i] = tbl[i] end
end
