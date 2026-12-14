-- stuck.lua (guest) -- waits for the "right moment" by spinning
local ready = false
function frame(t, out)
  if t > 2.5 then
    while not ready do end
  end
  for i = 1, N do out[i] = 180 end
end
