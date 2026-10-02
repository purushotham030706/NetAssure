# Junos OS Security Configuration: SSH

## Connection Limit
The `set system services ssh connection-limit` command specifies the maximum number of simultaneous SSH connections allowed per source IP address or globally.
Example: `set system services ssh connection-limit 10`
Limits the number of concurrent SSH sessions to 10.

## Rate Limit
The `set system services ssh rate-limit` command restricts the number of incoming connection requests per minute.
Example: `set system services ssh rate-limit 3`

## Root Login
To restrict root login over SSH, use `set system services ssh root-login deny`. This ensures that administrators must log in with individual credentials and use `su` or `sudo`.
