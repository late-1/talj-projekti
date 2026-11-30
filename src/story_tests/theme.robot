*** Settings ***
Documentation  US#59 Themes: the user can choose a color theme for the application.
...  Acceptance criteria:
...  1. On the left side of log out in the top bar there is a theme menu that looks like the more, bibtex and tags buttons.
...  2. The menu has the themes dark, light, purple, blue and green, and the chosen theme is underlined.
...  3. The choice stays from page to page and on the next visit. The default is light.
...  4. After choosing a theme the user returns to the same page, and for example the search is kept.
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

Open Theme Menu
    Click  id=theme-menu >> summary
    Get Element States  .theme-menu-list  contains  visible

Theme Menu Should Be Closed
    Get Element States  .theme-menu-list  contains  hidden

Choose Theme
    [Arguments]  ${theme}
    Open Theme Menu
    Click  id=theme-${theme}

Page Background Should Be
    [Arguments]  ${color}
    Get Style  body  background-color  ==  ${color}

*** Test Cases ***
Theme menu is left of log out and looks like the other menus
    Go To  ${HOME_URL}/references
    ${theme}=  Get BoundingBox  id=theme-menu >> summary
    ${logout}=  Get BoundingBox  .nav-right >> text=log out
    Should Be True  ${theme}[x] + ${theme}[width] < ${logout}[x]
    Should Be True  abs(${theme}[y] - ${logout}[y]) < 2
    Get Text  id=theme-menu >> summary  ==  theme
    ${font}=  Get Style  .nav-right >> text=log out  font-size
    Get Style  id=theme-menu >> summary  font-size  ==  ${font}
    # a thin corner after the word, as in the more menu
    ${chevron}=  Evaluate JavaScript  id=theme-menu >> summary
    ...  (summary) => getComputedStyle(summary, "::after").borderRightWidth
    Should Be Equal  ${chevron}  1px
    Theme Menu Should Be Closed

Menu lists the themes and light is chosen at first
    Go To  ${HOME_URL}/references
    Open Theme Menu
    FOR  ${index}  ${name}  IN ENUMERATE  @{THEMES}
        Get Text  .theme-menu-list a >> nth=${index}  ==  ${name}
    END
    Get Style  id=theme-light  text-decoration-line  ==  underline
    Get Style  id=theme-dark  text-decoration-line  ==  none
    Page Background Should Be  rgb(255, 255, 255)

Choosing a theme changes the colors and stays on the same page
    Add Article  Clean Code
    Go To  ${HOME_URL}/references?query=clean
    Choose Theme  dark
    Get Url  ==  ${HOME_URL}/references?query=clean
    Get Element Count  .reference-card  ==  1
    Page Background Should Be  rgb(42, 39, 36)
    Get Style  body  color  ==  rgb(237, 232, 223)
    Open Theme Menu
    Get Style  id=theme-dark  text-decoration-line  ==  underline
    Get Style  id=theme-light  text-decoration-line  ==  none

Chosen theme stays on other pages
    Go To  ${HOME_URL}/references
    Choose Theme  purple
    Go To  ${HOME_URL}/add
    Page Background Should Be  rgb(31, 31, 40)
    Click  text=log out
    # also the login page has the chosen colors
    Page Background Should Be  rgb(31, 31, 40)
    Submit Login  maija  ${PASSWORD}
    Page Background Should Be  rgb(31, 31, 40)

Every theme has its own background
    Go To  ${HOME_URL}/references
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
    Go To  ${HOME_URL}/references
    Choose Theme  dark
    Click  .reference-select >> nth=0
    Get Style  .reference-card >> nth=0  background-color  ==  rgb(55, 51, 47)
    Get Style  .reference-card >> nth=1  background-color  ==  rgba(0, 0, 0, 0)

Top bar texts are bone white in the purple, blue and green themes
    Go To  ${HOME_URL}/references
    FOR  ${name}  IN  purple  blue  green
        Choose Theme  ${name}
        Get Style  .brand  color  ==  rgb(237, 232, 223)
        Get Style  .nav-right >> text=log out  color  ==  rgb(237, 232, 223)
        # the rest of the page has the color of the theme
        ${text}=  Get Style  body  color
        Should Not Be Equal  ${text}  rgb(237, 232, 223)
    END

Escape and a click outside close the menu
    Go To  ${HOME_URL}/references
    Open Theme Menu
    Keyboard Key  press  Escape
    Theme Menu Should Be Closed
    Open Theme Menu
    Click  .brand
    Theme Menu Should Be Closed

Top bar has room for the menu on a narrow screen
    Set Viewport Size  360  740
    Go To  ${HOME_URL}/references
    # the name is on its own row above the links
    ${brand}=  Get BoundingBox  .brand
    ${add}=  Get BoundingBox  .nav-left >> text=add
    ${theme}=  Get BoundingBox  id=theme-menu >> summary
    ${logout}=  Get BoundingBox  .nav-right >> text=log out
    Should Be True  ${brand}[y] + ${brand}[height] <= ${add}[y]
    Should Be True  abs(${add}[y] - ${theme}[y]) < 2
    Should Be True  ${theme}[x] + ${theme}[width] < ${logout}[x]
    Should Be True  ${logout}[x] + ${logout}[width] <= 360
    Open Theme Menu
    ${list}=  Get BoundingBox  .theme-menu-list
    Should Be True  ${list}[x] >= 0 and ${list}[x] + ${list}[width] <= 360
    [Teardown]  Set Viewport Size  1280  720
