Windows Failed Logon Investigation Notes



Hostname and test-account details were removed from the public version.



What I wanted to test



I wanted to see what Windows actually records when somebody enters the wrong password during a local login.



Instead of waiting for a random failed login to happen, I created a temporary local account and generated the events myself.



Setting up the test



I first checked whether Windows was auditing logon activity:



auditpol /get /subcategory:"Logon"



The system was already set to record both successful and failed logons.



I then created a temporary local account, locked the computer, selected that account, and entered the wrong password a few times on purpose.



After signing back into my normal account, I searched the Security log for Event ID 4625.



Finding the failed logons



I used PowerShell to pull recent failed logons:



Get-WinEvent -FilterHashtable @{

&#x20;   LogName='Security'

&#x20;   Id=4625

&#x20;   StartTime=(Get-Date).AddMinutes(-15)

} | Select-Object TimeCreated, Id, Message



That returned three failed logon events from the test.



I opened one of them in more detail so I could look through the fields instead of only seeing the Event ID.



Event details



The event showed:



Event ID: 4625



Logon Type: 2



Account: \[LAB TEST ACCOUNT]



Source Network Address: 127.0.0.1



Failure Reason: Unknown user name or bad password



Status: 0xC000006D



Substatus: 0xC000006A



Caller Process: C:\\Windows\\System32\\svchost.exe



Logon Process: User32



Authentication Package: Negotiate



How I read it



The first useful field was Logon Type 2.



Type 2 is an interactive login, which matched what I had done from the Windows lock screen.



The source address was 127.0.0.1, which is the local loopback address. That also fit the test because the activity happened on the computer itself.



The general status code 0xC000006D told me the login failed.



The more useful part was the substatus:



0xC000006A



That means the account was valid, but the password was incorrect.



That lined up exactly with the test account and the wrong password I had entered.



My assessment



I treated the activity as benign.



There was a clear explanation for the event, and the account, timing, logon type, source, and failure code all matched what I had done.



The bigger lesson for me was that a 4625 by itself is not enough to say something malicious happened.



If I came across this without already knowing the cause, I would want to check things like:



how many failures happened



which accounts were involved



where the attempts came from



whether a successful 4624 happened afterward



whether the same source was trying multiple accounts



whether an account lockout happened



whether the same behavior showed up on other systems



That would help separate a simple mistyped password from something more suspicious like brute force or password spraying.



Cleanup



After I finished the test, I removed the temporary account:



Remove-LocalUser -Name "\[LAB TEST ACCOUNT]"



What I took away from it



This lab was pretty simple, but it helped make Event ID 4625 feel less abstract.



Before doing it, I mainly knew that 4625 meant "failed login."



Now I have a better idea of which fields tell me what kind of login it was, why it failed, and what I would want to check next if I did not already know the reason.
