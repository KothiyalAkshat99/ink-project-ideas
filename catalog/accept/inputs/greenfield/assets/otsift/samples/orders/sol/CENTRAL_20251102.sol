# OMS pilot export - Central area - 2025-11-02
# converted from typed sheets by the planning office

order SO-1447-0213
station QASR-380
window 2025-11-02 06:00 .. 2025-11-02 14:00 AST
purpose "عزل المغذي 4 لاختبار الحماية / isolate Feeder 4 for relay testing"
authorised E-1182
step 1 open CB-412
step 2 open DS-412A after 1
step 3 close ES-412 after 2
step 4 open ES-412 after 3
step 5 close DS-412A after 4
step 6 close CB-412 after 5
end

order SO-1447-0219
station NAKHEEL-132
window 2025-11-02 09:00 .. 2025-11-02 11:00 AST
purpose "Feeder 1 breaker trip test"
authorised E-1027
step 1 open CB-110
step 2 close CB-110 after 1
end

standing ST-1447-007
station NAKHEEL-132
valid 2025-10-01 .. 2026-03-31
days sun mon tue wed thu
hours 07:00 .. 15:00 AST
allow open close CAP-1 CAP-2 CAP-3
end
