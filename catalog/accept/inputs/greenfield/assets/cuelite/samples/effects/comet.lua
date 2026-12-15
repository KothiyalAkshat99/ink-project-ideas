-- comet.lua: a bright head with a fading tail running along the target.
-- params: speed (fixtures per second, default 6), tail (fixtures, default 5)
local speed = params.speed or 6
local tail = params.tail or 5
local fade = {}
for d = 0, 63 do
  if d <= tail then fade[d] = 255 * (1 - d / (tail + 1)) else fade[d] = 0 end
end

function frame(t, out)
  local head = (t * speed) % N
  for i = 1, N do
    local d = math.floor((head - (i - 1)) % N)
    if d > 63 then d = 63 end
    local v = fade[d]
    if v > out[i] then out[i] = v end
  end
end
