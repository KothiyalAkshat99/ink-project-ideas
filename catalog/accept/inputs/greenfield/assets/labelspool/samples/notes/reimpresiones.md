# Reimpresiones (Rosa, enero 2026)

Reception reprints damaged or lost labels: labelspool reprint <specimen id> --user <user> --reason <reason>
[--supervisor <code>]. The reprint goes to the pool the label first went to (the next printer by the round
robin, same down rules), with the extra line ^FO280,8^A0N,20,20^FDREIMPRESION <n>^FS before ^XZ (n = 1, 2, ...).
A third or later reprint of the same specimen needs a supervisor code (codes in supervisores.csv); without it the
reprint is refused (ERR A2) and the refusal is audited too.
Reasons: DANADO, PERDIDO, ILEGIBLE, OTRO.
labelspool audit writes one line per reprint request: when (the request's time as given with --at, Lima),
specimen, order_id, user, reason, n (0 when refused), printer (empty when refused), result (OK or A2).
