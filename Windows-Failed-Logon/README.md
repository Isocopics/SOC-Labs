# Windows Failed Logon Investigation

## Why I did this

After looking at successful Windows logons, I wanted to see what Windows records when a login fails.

For this lab I created a temporary local account, entered the wrong password a few times on purpose, and then looked through the resulting Event ID `4625` entries.

I mostly wanted to get past the idea of “4625 = failed login” and understand which fields actually explain what happened.

## What I found

The event I focused on showed:

- Event ID: `4625`
- Logon Type: `2`
- Source Network Address: `127.0.0.1`
- Status: `0xC000006D`
- Substatus: `0xC000006A`
- Logon Process: `User32`
- Authentication Package: `Negotiate`

Logon Type `2` matched an interactive sign-in at the computer.

The substatus `0xC000006A` was more useful than the general failure message because it showed that the account existed, but the password entered was wrong.

That matched exactly what I had done during the test.

## How I read the event

I treated this as benign because I already had a clear explanation for it.

The account, timing, logon type, local source, and incorrect-password code all lined up with the test I had just performed.

The main thing I took from this is that Event ID `4625` is only the starting point. If I did not already know why the event happened, I would want to look at things like how many failures there were, which accounts were involved, where the attempts came from, and whether any successful logons happened afterward.

## What I practiced

- Windows Security logs
- Event ID `4625`
- Windows logon types
- status and substatus codes
- PowerShell
- authentication triage
- deciding whether an event has a reasonable explanation

For the longer walkthrough and the commands I used, see [investigationnotes.md](investigationnotes.md).