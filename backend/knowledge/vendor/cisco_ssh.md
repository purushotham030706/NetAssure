# Cisco IOS Security Configuration Guide: SSH Configuration

## SSH Timeout
The `ip ssh time-out` command configures the SSH idle timeout interval in seconds.
Syntax: `ip ssh time-out <seconds>`
Range: 1 to 120 (some versions support up to 600 or 3600 seconds, but 300 is a common value).
If an SSH session remains idle for the specified number of seconds, the session is closed automatically.

## SSH Authentication Retries
The `ip ssh authentication-retries` command specifies the number of times a user can fail to authenticate before the connection is dropped.
Syntax: `ip ssh authentication-retries <integer>`
Range: 0 to 5.
Default: 3.

## Disabling Telnet
To disable Telnet and only allow SSH, use `transport input ssh` under the VTY line configuration.
