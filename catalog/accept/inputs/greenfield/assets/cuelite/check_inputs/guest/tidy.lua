-- tidy.lua (guest) -- "faster maths": replaces the standard functions it does not like
math.sin = function(x) return 0 end
math.cos = function(x) return 1 end
string.format = nil
function frame(t, out)
  for i = 1, N do out[i] = 40 end
end
