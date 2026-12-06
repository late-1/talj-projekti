*** Settings ***
Documentation  US#70 Administrator: the administrator can list the users and delete their accounts.
...  Acceptance criteria:
...  1. An administrator is created, and its password is set, with the command uv run python src/admin.py admin, which asks for the password twice. An ordinary user cannot be made an administrator.
...  2. The top bar of an administrator has users in place of add and view. An administrator has no references: the reference pages lead to the users page.
...  3. The users page lists every user with the number of their references. Administrators are marked admin and cannot be deleted.
...  4. An ordinary user is deleted with delete and a confirmation, together with all their references, tags and notes. The deleted user cannot log in. A cancelled confirmation deletes nothing.
...  5. The profile page of an administrator has the password and the theme but not delete account.
...
...  The tests create the administrator admin through a route of the test mode; the command itself is tested with unit tests (admin_test.py).
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application With Users

*** Variables ***
${ADMIN_PASSWORD}  admin-password

*** Keywords ***
Reset Application With Users
    Reset Application
    Go To  ${HOME_URL}/create_test_admin
    Create User With An Article  maija
    Create User  matti

Create User With An Article
    [Arguments]  ${username}
    Submit Registration  ${username}  ${PASSWORD}  ${PASSWORD}
    Go To  ${HOME_URL}/add
    Fill Text  id=author  Martin, Robert
    Fill Text  id=title  Clean Code
    Fill Text  id=journal  Journal of Software
    Fill Text  id=year  2008
    Click  input[type="submit"]
    Get Text  .flash  *=  Reference added
    Click  text=log out

Log In As Admin
    Submit Login  admin  ${ADMIN_PASSWORD}
    Get Url  ==  ${HOME_URL}/users

Row Of
    [Arguments]  ${username}
    RETURN  .user-row:has(.user-name:text-is("${username}"))

Delete User
    [Arguments]  ${username}  ${answer}=accept
    ${row}=  Row Of  ${username}
    # the browser asks for a confirmation with this text
    ${dialog}=  Promise To  Wait For Alert  action=${answer}
    ...  text=Delete the user ${username} and all their references?
    Click  ${row} >> text=delete
    Wait For  ${dialog}

*** Test Cases ***
Administrator has users in place of add and view
    Log In As Admin
    Get Text  .nav-left  ==  users
    Get Style  .nav-left >> text=users  text-decoration-line  ==  underline
    Get Element Count  .nav-left >> text=add  ==  0
    Get Element Count  .nav-left >> text=view  ==  0
    Get Element Count  .nav-right >> text=profile  ==  1
    Get Element Count  .nav-right >> text=log out  ==  1

Ordinary user has no users in the top bar
    Submit Login  maija  ${PASSWORD}
    Get Element Count  .nav-left >> text=users  ==  0
    Get Element Count  .nav-left >> text=add  ==  1

Reference pages lead the administrator to the users page
    Log In As Admin
    FOR  ${page}  IN  /add  /references
        Go To  ${HOME_URL}${page}
        Get Url  ==  ${HOME_URL}/users
    END

Users page lists every user with the number of references
    Log In As Admin
    Get Text  h1  ==  users
    Get Text  .user-name >> nth=0  ==  admin
    Get Text  .user-name >> nth=1  ==  maija
    Get Text  .user-name >> nth=2  ==  matti
    ${admin}=  Row Of  admin
    ${maija}=  Row Of  maija
    ${matti}=  Row Of  matti
    Get Text  ${admin} >> .user-info  ==  admin
    Get Text  ${maija} >> .user-info  ==  1 reference
    Get Text  ${matti} >> .user-info  ==  0 references
    # the administrator has no delete
    Get Element Count  ${admin} >> text=delete  ==  0
    Get Element Count  ${maija} >> text=delete  ==  1

Delete is at the right edge of the row
    Log In As Admin
    ${maija}=  Row Of  maija
    ${row}=  Get BoundingBox  ${maija}
    ${delete}=  Get BoundingBox  ${maija} >> text=delete
    ${name}=  Get BoundingBox  ${maija} >> .user-name
    Should Be True  abs((${row}[x] + ${row}[width]) - (${delete}[x] + ${delete}[width])) < 2
    Should Be True  abs(${name}[x] - ${row}[x]) < 2

User is deleted after the confirmation
    Log In As Admin
    Delete User  maija
    Get Text  .flash  ==  User maija deleted
    Get Url  ==  ${HOME_URL}/users
    Get Element Count  .user-row  ==  2
    Get Element Count  .user-name >> text=maija  ==  0
    Click  text=log out
    Submit Login  maija  ${PASSWORD}
    Get Text  .flash  ==  Wrong username or password
    # the username is free again, and the references are gone
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}
    User Should Be Logged In
    Get Element Count  .reference-card  ==  0

Cancelled confirmation deletes nothing
    Log In As Admin
    Delete User  maija  dismiss
    Get Element Count  .flash  ==  0
    Reload
    Get Element Count  .user-row  ==  3
    ${maija}=  Row Of  maija
    Get Text  ${maija} >> .user-info  ==  1 reference

Administrator profile has the password and the theme but not delete account
    Log In As Admin
    Click  .nav-right >> text=profile
    Get Text  id=profile-name  ==  admin
    Get Element Count  id=change-password  ==  1
    Get Element Count  id=theme  ==  1
    Get Element Count  id=delete-account  ==  0
    # the line is above the themes also without delete account
    Get Style  id=theme  border-top-style  ==  solid

Users page fits on a narrow screen
    Set Viewport Size  360  740
    Log In As Admin
    ${maija}=  Row Of  maija
    ${delete}=  Get BoundingBox  ${maija} >> text=delete
    Should Be True  ${delete}[x] + ${delete}[width] <= 360
    [Teardown]  Set Viewport Size  1280  720
