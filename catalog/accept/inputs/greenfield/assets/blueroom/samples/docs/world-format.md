# World format (what the generator writes, what the scorer reads)

A world is a folder:
- world.json: format ("blueroom-world 1"), company, seed, days, start date, scenario pack, scenarios;
- hosts.csv: host,kind,owner,site,ip;
- events/<YYYY-MM-DD>.jsonl: one JSON object per line, in time order: id (e0000001...), ts (UTC, ISO 8601 with
  milliseconds and Z), type (auth | dns | fw | proc), host, user, then per type:
  auth: src_ip, outcome (success | failure), method (kerberos | ntlm), target_host;
  dns: query, qtype, answer;  fw: src_ip, dst_ip, dst_port, action (allow | deny), bytes;
  proc: parent, image, cmd, pid;
- labels.csv: event_id,scenario,step,step_name - ground truth for every injected event (background is unlabelled).
Default scale: about 5 million events per 30 days for the default company (2,000 hosts), configurable.
