*** Settings ***
Documentation  US#59 Themes: the user can choose a color theme for the application.
...  Acceptance criteria:
...  1. The themes are the last section of the profile page, as text links in a row (changed by US#104; earlier a theme menu in the top bar).
...  2. The themes are dark, light, purple, blue and green, and the chosen theme is underlined.
...  3. The choice stays from page to page and on the next visit. The default is light.
...  4. After choosing a theme the user returns to the profile page (changed by US#104).
...  5. In the dark themes the background of the selected reference is a little lighter than the rest of the background.
...  6. Pages have the right colors as soon as they load and do not flash white (unit tests: theme_test.py check that the theme is set on the page by the server).
Resource  resource.robot
Library   Collections
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application And Log In

*** Variables ***
@{THEMES}  dark  light  purple  blue  green

*** Keywords ***
Reset Application And Log In
    # the theme is remembered in a cookie, so every test starts from light
    Clear All Cookies Of The Context
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}

Clear All Cookies Of The Context
    Delete All Cookies

Add Article
    [Arguments]  ${title}
    Go To  ${HOME_URL}/add
    Fill Text  id=author  Martin, Robert
    Fill Text  id=title  ${title}
    Fill Text  id=journal  Journal of Software
    Fill Text  id=year  2008
    Click  input[type="submit"]
    Get Text  .flash  *=  Reference added

Choose Theme
    [Arguments]  ${theme}
    Go To  ${HOME_URL}/profile
    Click  id=theme-${theme}
    # the page is loaded again with the theme chosen
    Get Attribute  id=theme-${theme}  aria-current  ==  true

Page Background Should Be
    [Arguments]  ${color}
    Get Style  body  background-color  ==  ${color}

*** Test Cases ***
Themes are last on the profile page and light is chosen at first
    Go To  ${HOME_URL}/profile
    FOR  ${index}  ${name}  IN ENUMERATE  @{THEMES}
        Get Text  .theme-choice a >> nth=${index}  ==  ${name}
    END
    Get Text  id=theme-heading  ==  theme
    ${delete}=  Get BoundingBox  id=delete-account
    ${themes}=  Get BoundingBox  id=theme
    Should Be True  ${delete}[y] + ${delete}[height] <= ${themes}[y]
    # the themes are in a row
    ${dark}=  Get BoundingBox  id=theme-dark
    ${green}=  Get BoundingBox  id=theme-green
    Should Be True  abs(${dark}[y] - ${green}[y]) < 2
    Get Style  id=theme-light  text-decoration-line  ==  underline
    Get Style  id=theme-dark  text-decoration-line  ==  none
    Page Background Should Be  rgb(255, 255, 255)

Choosing a theme changes the colors and stays on the profile page
    Choose Theme  dark
    Get Url  ==  ${HOME_URL}/profile
    Page Background Should Be  rgb(42, 39, 36)
    Get Style  body  color  ==  rgb(237, 232, 223)
    Get Style  id=theme-dark  text-decoration-line  ==  underline
    Get Style  id=theme-light  text-decoration-line  ==  none

Chosen theme stays on other pages
    Choose Theme  purple
    Go To  ${HOME_URL}/add
    Page Background Should Be  rgb(31, 31, 40)
    Click  text=log out
    # also the login page has the chosen colors
    Page Background Should Be  rgb(31, 31, 40)
    Submit Login  maija  ${PASSWORD}
    Page Background Should Be  rgb(31, 31, 40)

Every theme has its own background
    ${backgrounds}=  Create List
    FOR  ${name}  IN  @{THEMES}
        Choose Theme  ${name}
        ${background}=  Get Style  body  background-color
        Should Not Contain  ${backgrounds}  ${background}
        Append To List  ${backgrounds}  ${background}
    END

Selected reference is a little lighter in a dark theme
    Add Article  Clean Code
    Add Article  Clean Architecture
    Choose Theme  dark
    Go To  ${HOME_URL}/references
    Click  .reference-select >> nth=0
    Get Style  .reference-card >> nth=0  background-color  ==  rgb(55, 51, 47)
    Get Style  .reference-card >> nth=1  background-color  ==  rgba(0, 0, 0, 0)

Top bar texts are bone white in the purple, blue and green themes
    FOR  ${name}  IN  purple  blue  green
        Choose Theme  ${name}
        Get Style  .brand  color  ==  rgb(237, 232, 223)
        Get Style  .nav-right >> text=log out  color  ==  rgb(237, 232, 223)
        Get Style  .nav-right >> text=profile  color  ==  rgb(237, 232, 223)
        # the rest of the page has the color of the theme
        ${text}=  Get Style  body  color
        Should Not Be Equal  ${text}  rgb(237, 232, 223)
    END

Themes fit on a narrow screen
    Set Viewport Size  360  740
    Go To  ${HOME_URL}/profile
    FOR  ${name}  IN  @{THEMES}
        ${link}=  Get BoundingBox  id=theme-${name}
        Should Be True  ${link}[x] >= 0 and ${link}[x] + ${link}[width] <= 360
    END
    [Teardown]  Set Viewport Size  1280  720
