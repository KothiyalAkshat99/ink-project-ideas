-- odd.lua (guest) -- writes whatever it computes
function frame(t, out)
  for i = 1, N do
    if i % 4 == 1 then out[i] = 0 / 0
    elseif i % 4 == 2 then out[i] = "255"
    elseif i % 4 == 3 then out[i] = -40
    else out[i] = 1e9 end
  end
end
