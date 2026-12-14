-- breathe.lua: all fixtures of the target rise and fall together, between the cue's level and `peak`.
-- params: period (seconds, default 6), peak (default 255)
local period = params.period or 6
local peak = params.peak or 255

function frame(t, out)
  local k = (1 - math.cos(2 * math.pi * t / period)) / 2
  for i = 1, N do
    out[i] = out[i] + (peak - out[i]) * k
  end
end
