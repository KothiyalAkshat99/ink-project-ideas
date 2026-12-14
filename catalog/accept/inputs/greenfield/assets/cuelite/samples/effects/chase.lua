-- chase.lua: one fixture at a time at `level`, the rest left at the cue's level.
-- params: step (seconds per fixture, default 0.5), level (default 255)
local step = params.step or 0.5
local level = params.level or 255
local last = -1

function frame(t, out)
  local n = math.floor(t / step) % N + 1
  out[n] = level
  if n ~= last and n == 1 then
    print("chase round at", string.format("%.2f", t))
  end
  last = n
end
