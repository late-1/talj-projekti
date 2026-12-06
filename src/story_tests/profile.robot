*** Settings ***
Documentation  US#104 Profile page: the user can change the password and choose the theme on an own profile page.
...  Acceptance criteria:
...  1. The top bar has the link profile in place of the theme menu, left of log out. It is underlined on the profile page.
...  2. The profile page has the username on top with plenty of space below it, then the sections change password, delete account and theme, separated by thin lines.
...  3. The password is changed with the current password and the new one twice. A wrong current password and a new password that breaks the rules are told, and the password stays as it was. After the change the user stays logged in, and only the new password works.
...  4. The themes are the last section of the profile page (theme.robot).
...
...  US#66 Deleting the own account: the user can delete the own account on the profile page.
...  Acceptance criteria:
...  1. The delete account section of the profile page tells that the account and all its references, tags and notes are deleted and that this cannot be undone.
...  2. The account is deleted with the password and a confirmation of the browser, together with all the references, tags and notes of the user. Other users keep their data (unit tests: profile_test.py).
...  3. After deleting, the user is logged out and cannot log in any more, and the username is free again.
...  4. A wrong password or a cancelled confirmation deletes nothing.
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application And Open Profile

*** Variables ***
${NEW_PASSWORD}  another-password

*** Keywords ***
Reset Application And Open Profile
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}
    Click  .nav-right >> text=profile
    Get Url  ==  ${HOME_URL}/profile

Change Password
    [Arguments]  ${current}  ${password}  ${confirmation}=${password}
    Fill Text  id=current_password  ${current}
    Fill Text  id=password  ${password}
    Fill Text  id=password_confirmation  ${confirmation}
    Click  id=change-password-submit

Add Article
    Go To  ${HOME_URL}/add
    Fill Text  id=author  Martin, Robert
    Fill Text  id=title  Clean Code
    Fill Text  id=journal  Journal of Software
    Fill Text  id=year  2008
    Click  id=add-form-tag
    Type Text  id=new-form-tag  classics
    Keyboard Key  press  Enter
    Click  input[type="submit"]
    Get Text  .flash  *=  Reference added
    Go To  ${HOME_URL}/references
    Get Element Count  id=all-tags  ==  1
    Go To  ${HOME_URL}/profile

Delete Account
    [Arguments]  ${password}  ${answer}=accept
    Fill Text  id=delete_password  ${password}
    # the browser asks for a confirmation with this text
    ${dialog}=  Promise To  Wait For Alert  action=${answer}
    ...  text=Delete your account and all your references?
    Click  id=delete-account-submit
    Wait For  ${dialog}

Login Should Fail
    [Arguments]  ${password}
    Submit Login  maija  ${password}
    Get Text  .flash  ==  Wrong username or password
    User Should Not Be Logged In

*** Test Cases ***
Profile is left of log out and underlined on the profile page
    ${profile}=  Get BoundingBox  .nav-right >> text=profile
    ${logout}=  Get BoundingBox  .nav-right >> text=log out
    Should Be True  ${profile}[x] + ${profile}[width] < ${logout}[x]
    Should Be True  abs(${profile}[y] - ${logout}[y]) < 2
    ${font}=  Get Style  .nav-right >> text=log out  font-size
    Get Style  .nav-right >> text=profile  font-size  ==  ${font}
    Get Style  .nav-right >> text=profile  text-decoration-line  ==  underline
    Get Style  .nav-left >> text=view  text-decoration-line  ==  none
    Go To  ${HOME_URL}/references
    Get Style  .nav-right >> text=profile  text-decoration-line  ==  none
    Get Element Count  id=theme-menu  ==  0

Username is on top with plenty of space below it
    Get Text  id=profile-name  ==  maija
    ${name}=  Get BoundingBox  id=profile-name
    ${heading}=  Get BoundingBox  id=change-password-heading
    # clearly more than between a section heading and its first field
    ${label}=  Get BoundingBox  label[for="current_password"]
    ${space}=  Evaluate  ${heading}[y] - (${name}[y] + ${name}[height])
    ${heading_space}=  Evaluate  ${label}[y] - (${heading}[y] + ${heading}[height])
    Should Be True  ${space} >= 48
    Should Be True  ${space} > ${heading_space} * 2

Sections are in order and separated by lines
    Get Text  id=change-password-heading  ==  change password
    Get Text  id=delete-account-heading  ==  delete account
    Get Text  id=theme-heading  ==  theme
    ${password}=  Get BoundingBox  id=change-password
    ${delete}=  Get BoundingBox  id=delete-account
    ${theme}=  Get BoundingBox  id=theme
    Should Be True  ${password}[y] + ${password}[height] <= ${delete}[y]
    Should Be True  ${delete}[y] + ${delete}[height] <= ${theme}[y]
    Get Style  id=change-password  border-top-style  ==  none
    Get Style  id=delete-account  border-top-style  ==  solid
    Get Style  id=theme  border-top-style  ==  solid
    Get Text  id=delete-account  *=  Deletes your account and all your references, tags and notes.

Password is changed
    Change Password  ${PASSWORD}  ${NEW_PASSWORD}
    Get Text  .flash  ==  Password changed
    Get Url  ==  ${HOME_URL}/profile
    Get Text  id=profile-name  ==  maija
    Click  text=log out
    Login Should Fail  ${PASSWORD}
    Submit Login  maija  ${NEW_PASSWORD}
    User Should Be Logged In

Wrong current password is told and the password stays
    Change Password  wrong-password  ${NEW_PASSWORD}
    Get Text  .flash  ==  Current password is wrong
    Click  text=log out
    Submit Login  maija  ${PASSWORD}
    User Should Be Logged In

New passwords that do not match are told
    Change Password  ${PASSWORD}  ${NEW_PASSWORD}  something-else
    Get Text  .flash  ==  Passwords do not match

Browser asks for the fields of the new password
    Fill Text  id=current_password  ${PASSWORD}
    Click  id=change-password-submit
    Get Url  ==  ${HOME_URL}/profile
    ${valid}=  Evaluate JavaScript  id=password  (field) => field.validity.valid
    Should Not Be True  ${valid}
    Get Element Count  .flash  ==  0

Account is deleted after the confirmation
    Add Article
    Delete Account  ${PASSWORD}
    Get Text  .flash  ==  Account deleted
    Login Page Should Be Open
    Login Should Fail  ${PASSWORD}
    # the username is free again, and the references and tags are gone
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}
    User Should Be Logged In
    Get Element Count  .reference-card  ==  0
    Get Element Count  id=all-tags  ==  0

Cancelled confirmation deletes nothing
    Add Article
    Delete Account  ${PASSWORD}  dismiss
    Get Url  ==  ${HOME_URL}/profile
    Get Element Count  .flash  ==  0
    Go To  ${HOME_URL}/references
    Get Element Count  .reference-card  ==  1

Wrong password deletes nothing
    Add Article
    Delete Account  wrong-password
    Get Text  .flash  ==  Wrong password, the account was not deleted
    Get Url  ==  ${HOME_URL}/profile
    Go To  ${HOME_URL}/references
    Get Element Count  .reference-card  ==  1

Profile page and top bar fit on a narrow screen
    Set Viewport Size  360  740
    Go To  ${HOME_URL}/profile
    # the name is on its own row above the links
    ${brand}=  Get BoundingBox  .brand
    ${add}=  Get BoundingBox  .nav-left >> text=add
    ${profile}=  Get BoundingBox  .nav-right >> text=profile
    ${logout}=  Get BoundingBox  .nav-right >> text=log out
    Should Be True  ${brand}[y] + ${brand}[height] <= ${add}[y]
    Should Be True  abs(${add}[y] - ${profile}[y]) < 2
    Should Be True  ${profile}[x] + ${profile}[width] < ${logout}[x]
    Should Be True  ${logout}[x] + ${logout}[width] <= 360
    FOR  ${field}  IN  current_password  password  password_confirmation  delete_password
        ${box}=  Get BoundingBox  id=${field}
        Should Be True  ${box}[x] >= 0 and ${box}[x] + ${box}[width] <= 360
    END
    [Teardown]  Set Viewport Size  1280  720
