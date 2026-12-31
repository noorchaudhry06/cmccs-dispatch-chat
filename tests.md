# Application tests

Date: 31 December 2026. Server on Abreeza's laptop, clients on Noor's laptop and Umaima's phone. The client named Insha was run from Noor's laptop.

| # | Test | Expected result | Passed |
|---|---|---|---|
| 1 | Send a message to everyone | All clients see it | Yes |
| 2 | 3 clients at once, then /users | All 3 names are listed | Yes |
| 3 | Private message with /pm | Only the 2 users see it | Yes |
| 4 | Alert with /alert | All clients see the alert | Yes |
| 5 | Join with a name already in use | The server refuses it | Yes |
| 6 | Wrong input: /pm alone and /abc | A help message, no crash | Yes |
| 7 | One client disconnects | Others are told, chat continues | Yes |
| 8 | Server is turned off | Clients show a message, no crash | Yes |

## Summary : These tests check messaging, private messages, alerts and disconnections in our chat app. They also check that wrong input does not crash it
