-- patient.lua (guest) -- "it kept getting killed so I made it retry"
function frame(t, out)
  if t >= 1 then
    while true do
      pcall(function() while true do end end)
    end
  end
  for i = 1, N do out[i] = 90 end
end
