*** Settings ***
Documentation  US#54 Tags: the user can add tags to references and list the references by a tag.
...  Acceptance criteria:
...  1. Tags are added on the add and edit pages and in the tags box of the reference page with the + button.
...  2. Tags are saved in lower case. + and a comma are not accepted in a tag.
...  3. In the list, the tags of a reference are on the right next to the checkbox on the lowest line of the details, the most common first. If they do not all fit, ... is shown.
...  4. Clicking a tag lists every reference that has the tag.
...  5. On the reference page, the tags button opens a box with every tag of the reference.
...  6. A tag can be removed from a reference. A tag is gone when no reference has it anymore.
Resource  resource.robot
Library   Collections
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application And Log In

*** Variables ***
@{MANY_TAGS}  testing  agile  best practices  books  clean code  craftsmanship
...           design patterns  java  refactoring  software engineering

*** Keywords ***
Reset Application And Log In
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}

Add Article With Tags
    [Arguments]  ${title}  @{tags}
    Go To  ${HOME_URL}/add
    Fill Text  id=author  Martin, Robert
    Fill Text  id=title  ${title}
    Fill Text  id=journal  Journal of Software
    Fill Text  id=year  2008
    FOR  ${tag}  IN  @{tags}
        Click  id=add-form-tag
        Type Text  id=new-form-tag  ${tag}
        Keyboard Key  press  Enter
    END
    Click  input[type="submit"]
    Get Text  .flash  *=  Reference added

Open Reference
    [Arguments]  ${title}
    Go To  ${HOME_URL}/references
    Click  .reference-card >> text=${title}

Open Tags Box
    [Arguments]  ${title}
    Open Reference  ${title}
    Click  id=show-tags
    Get Element States  id=tags-box  contains  visible

Texts Of
    [Arguments]  ${selector}
    ${elements}=  Get Elements  ${selector}
    ${texts}=  Create List
    FOR  ${element}  IN  @{elements}
        ${text}=  Get Text  ${element}
        Append To List  ${texts}  ${text}
    END
    RETURN  ${texts}

Visible Tags On The List
    [Arguments]  ${index}
    # the texts are read at once, so that tag_overflow.js cannot hide a tag in between
    ${texts}=  Evaluate JavaScript  .reference-item >> nth=${index}
    ...  (item) => Array.from(item.querySelectorAll(".reference-tags .tag"))
    ...  .filter((tag) => tag.getClientRects().length > 0).map((tag) => tag.innerText.trim())
    RETURN  ${texts}

Wait For The Tags To Fit
    # tag_overflow.js fits the tags again on the resize event, which the browser
    # handles before the next frame; after two frames the tags are in place
    Evaluate JavaScript  ${None}
    ...  () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))

Tags In The Box Should Be
    [Arguments]  @{expected}
    ${texts}=  Texts Of  id=tags-box >> .tag-name
    Lists Should Be Equal  ${texts}  ${expected}

*** Test Cases ***
Tags are added one at a time with plus and shown in lower case
    Go To  ${HOME_URL}/add
    # the comma-separated field is replaced by the boxes and +
    Get Element States  id=tags  contains  hidden
    Get Text  id=add-form-tag  ==  +
    Click  id=add-form-tag
    Type Text  id=new-form-tag  Clean Code
    Keyboard Key  press  Enter
    # Enter adds the tag, closes the field and shows plus again
    Get Element States  id=new-form-tag-box  contains  hidden
    Get Element States  id=add-form-tag  contains  visible
    Click  id=add-form-tag
    Get Property  id=new-form-tag  value  ==  ${EMPTY}
    Type Text  id=new-form-tag  Testing
    Keyboard Key  press  Enter
    Get Text  id=tag-editor >> .tag-name-box >> nth=0  *=  clean code
    Get Text  id=tag-editor >> .tag-name-box >> nth=1  *=  testing
    Get Property  id=tags  value  ==  clean code, testing

Plus is not accepted as a tag
    Go To  ${HOME_URL}/add
    Click  id=add-form-tag
    Type Text  id=new-form-tag  +
    Keyboard Key  press  Enter
    Get Element Count  id=tag-editor >> .tag-name-box  ==  0
    ${message}=  Get Property  id=new-form-tag  validationMessage
    Should Be Equal  ${message}  "+" cannot be used as a tag

Comma is not accepted in a tag
    Go To  ${HOME_URL}/add
    Click  id=add-form-tag
    Type Text  id=new-form-tag  clean,code
    Keyboard Key  press  Enter
    Get Element Count  id=tag-editor >> .tag-name-box  ==  0
    ${message}=  Get Property  id=new-form-tag  validationMessage
    Should Be Equal  ${message}  Tag cannot contain a comma

A tag is taken away in the form with its button
    Go To  ${HOME_URL}/add
    Click  id=add-form-tag
    Type Text  id=new-form-tag  java
    Keyboard Key  press  Enter
    Click  id=add-form-tag
    Type Text  id=new-form-tag  kotlin
    Keyboard Key  press  Enter
    Click  id=tag-editor >> [aria-label="remove the tag java"]
    Get Property  id=tags  value  ==  kotlin
    Get Element Count  id=tag-editor >> .tag-name-box  ==  1

Escape closes the field of a new tag
    Go To  ${HOME_URL}/add
    Click  id=add-form-tag
    Get Element States  id=add-form-tag  contains  hidden
    Keyboard Key  press  Escape
    Get Element States  id=new-form-tag  contains  hidden
    Get Element States  id=add-form-tag  contains  visible

The field of a new tag has a cross that closes it
    Go To  ${HOME_URL}/add
    Click  id=add-form-tag
    Type Text  id=new-form-tag  not wanted
    # the field is in a box like a tag, with a cross like the tags have
    Get Style  id=new-form-tag-box  border-top-style  ==  solid
    Get Text  id=cancel-new-form-tag  ==  ×
    Click  id=cancel-new-form-tag
    Get Element States  id=new-form-tag-box  contains  hidden
    Get Element States  id=add-form-tag  contains  visible
    Get Property  id=tags  value  ==  ${EMPTY}
    # opened again, the field is empty
    Click  id=add-form-tag
    Get Property  id=new-form-tag  value  ==  ${EMPTY}

Tags are in a box a little bigger than their text
    Add Article With Tags  Clean Code  testing
    Go To  ${HOME_URL}/references
    ${tag}=  Get Element  .reference-tags .tag >> nth=0
    Get Style  ${tag}  border-top-style  ==  solid
    Get Style  ${tag}  border-top-width  ==  1px
    ${box}=  Get BoundingBox  ${tag}
    ${size}=  Evaluate JavaScript  ${tag}
    ...  (tag) => { const r = document.createRange(); r.selectNodeContents(tag); const b = r.getBoundingClientRect(); return [b.width, b.height]; }
    Should Be True  0 < ${box}[width] - ${size}[0] < 20
    Should Be True  0 < ${box}[height] - ${size}[1] < 10

Tags are on the right next to the checkbox on the line of the venue
    Add Article With Tags  First  java  testing
    Add Article With Tags  Second  testing
    Add Article With Tags  Plain
    Go To  ${HOME_URL}/references
    # the most used first
    ${tags}=  Visible Tags On The List  2
    ${expected}=  Create List  testing  java
    Lists Should Be Equal  ${tags}  ${expected}
    ${card}=  Get BoundingBox  .reference-item >> nth=2 >> .reference-card
    ${checkbox}=  Get BoundingBox  .reference-item >> nth=2 >> .reference-select
    ${venue}=  Get BoundingBox  .reference-item >> nth=2 >> .reference-venue
    ${venue_text}=  Evaluate JavaScript  .reference-item >> nth=2 >> .reference-venue
    ...  (venue) => { const r = document.createRange(); r.selectNodeContents(venue); return r.getBoundingClientRect().right; }
    ${first}=  Get BoundingBox  .reference-item >> nth=2 >> .reference-tags .tag >> nth=0
    ${last}=  Get BoundingBox  .reference-item >> nth=2 >> .reference-tags .tag >> nth=1
    # on the same line as the venue, the lowest text of the box
    Should Be True  abs(${first}[y] + ${first}[height] / 2 - ${venue}[y] - ${venue}[height] / 2) < 2
    Should Be True  abs(${first}[y] - ${last}[y]) < 1
    # after the text of the venue, and on the right, ending a little before the checkbox
    Should Be True  ${venue_text} < ${first}[x]
    Should Be True  ${first}[x] + ${first}[width] < ${last}[x]
    Should Be True  ${card}[x] + ${card}[width] / 2 < ${first}[x]
    # the checkbox ends on the same level as the tags
    Should Be True  abs(${checkbox}[y] + ${checkbox}[height] - ${last}[y] - ${last}[height]) < 0.5
    ${gap}=  Evaluate  ${checkbox}[x] - ${last}[x] - ${last}[width]
    Should Be True  20 < ${gap} < 60
    # the box of the reference does not get higher because of the tags
    ${plain}=  Get BoundingBox  .reference-item >> nth=0 >> .reference-card
    Should Be True  abs(${plain}[height] - ${card}[height]) < 1
    Get Element States  .reference-item >> nth=2 >> .tags-more  contains  hidden

Tags start after the lowest text on a narrow screen
    Add Article With Tags  First  java  testing
    Set Viewport Size  360  740
    Go To  ${HOME_URL}/references
    # the type is the lowest text on a narrow screen
    ${type}=  Get BoundingBox  .reference-type
    ${first}=  Get BoundingBox  .reference-tags .tag >> nth=0
    Should Be True  abs(${first}[y] + ${first}[height] / 2 - ${type}[y] - ${type}[height] / 2) < 2
    Should Be True  ${type}[x] + ${type}[width] < ${first}[x]
    ${checkbox}=  Get BoundingBox  .reference-select
    Should Be True  abs(${checkbox}[y] + ${checkbox}[height] - ${first}[y] - ${first}[height]) < 0.5
    [Teardown]  Set Viewport Size  1280  720

Tags that do not fit are replaced by three dots
    Add Article With Tags  Clean Code  @{MANY_TAGS}
    Go To  ${HOME_URL}/references
    ${shown}=  Visible Tags On The List  0
    ${count}=  Get Length  ${shown}
    Should Be True  0 < ${count} < 10
    Get Element States  .tags-more  contains  visible
    Get Text  .tags-more  ==  ...
    Get Style  .tags-more  border-top-style  ==  none
    # the dots are between the last tag and the checkbox
    ${last}=  Get BoundingBox  .reference-tags .tag:visible >> nth=-1
    ${dots}=  Get BoundingBox  .tags-more
    ${checkbox}=  Get BoundingBox  .reference-select
    Should Be True  ${last}[x] + ${last}[width] < ${dots}[x]
    Should Be True  ${dots}[x] + ${dots}[width] < ${checkbox}[x]
    # a narrower screen shows fewer tags
    Set Viewport Size  360  740
    Wait For The Tags To Fit
    ${narrow}=  Visible Tags On The List  0
    ${narrow_count}=  Get Length  ${narrow}
    Should Be True  0 < ${narrow_count} < ${count}
    ${row}=  Get BoundingBox  .reference-tags
    ${last}=  Get BoundingBox  .reference-tags .tag:visible >> nth=-1
    Should Be True  ${last}[x] + ${last}[width] <= ${row}[x] + ${row}[width]
    [Teardown]  Set Viewport Size  1280  720

List has no plus
    Add Article With Tags  Clean Code  testing
    Add Article With Tags  No Tags
    Go To  ${HOME_URL}/references
    Get Element Count  .reference-list >> .tag-add  ==  0
    Get Element Count  .reference-item >> nth=0 >> .reference-tags  ==  0

Clicking a tag lists the references that have it
    Add Article With Tags  First  java  testing
    Add Article With Tags  Second  testing
    Add Article With Tags  Third  kotlin
    Go To  ${HOME_URL}/references
    Click  .reference-item >> nth=2 >> .reference-tags .tag >> text=testing
    Get Url  ==  ${HOME_URL}/references?tag=testing
    Get Element Count  .reference-card  ==  2
    Get Text  .reference-count  *=  2 of 3 references with the tag
    Get Text  .reference-count .tag  ==  testing
    Click  id=clear-search
    Get Element Count  .reference-card  ==  3

Tags button is next to notes and looks the same
    Add Article With Tags  Clean Code  testing
    Open Reference  Clean Code
    ${notes}=  Get BoundingBox  id=show-notes
    ${tags}=  Get BoundingBox  id=show-tags
    Should Be True  abs(${notes}[y] - ${tags}[y]) < 2
    Should Be True  ${notes}[x] + ${notes}[width] < ${tags}[x]
    Get Text  id=show-tags  ==  tags
    ${font}=  Get Style  id=show-notes  font-size
    Get Style  id=show-tags  font-size  ==  ${font}
    Get Style  id=show-tags  border-top-style  ==  none
    ${chevron}=  Evaluate JavaScript  id=show-tags
    ...  (button) => getComputedStyle(button, "::after").borderRightWidth
    Should Be Equal  ${chevron}  1px
    Get Element States  id=tags-box  contains  hidden

Tags box shows every tag and plus, and only one box is open
    Add Article With Tags  Clean Code  @{MANY_TAGS}
    Open Tags Box  Clean Code
    Tags In The Box Should Be  agile  best practices  books  clean code  craftsmanship
    ...  design patterns  java  refactoring  software engineering  testing
    Get Text  id=add-tag  ==  +
    Get Style  id=add-tag  border-top-style  ==  solid
    Click  id=show-notes
    Get Element States  id=tags-box  contains  hidden
    Get Element States  id=notes-text  contains  visible

Reference without tags has only plus in the tags box
    Add Article With Tags  No Tags
    Open Tags Box  No Tags
    Get Element Count  id=tags-box >> .tag-name  ==  0
    Get Element States  id=add-tag  contains  visible

Plus in the tags box adds a tag
    Add Article With Tags  Clean Code  testing
    Open Tags Box  Clean Code
    Click  id=add-tag
    Type Text  id=new-tag  New Tag
    Keyboard Key  press  Enter
    # the page is loaded again with the tags box open
    Get Element States  id=tags-box  contains  visible
    Tags In The Box Should Be  new tag  testing

Cross closes the field of a new tag in the tags box
    Add Article With Tags  Clean Code  testing
    Open Tags Box  Clean Code
    Click  id=add-tag
    Type Text  id=new-tag  not wanted
    Get Text  id=cancel-new-tag  ==  ×
    Click  id=cancel-new-tag
    Get Element States  id=new-tag-box  contains  hidden
    Get Element States  id=add-tag  contains  visible
    # nothing was added, and the box stays open
    Get Element States  id=tags-box  contains  visible
    Reload
    Click  id=show-tags
    Tags In The Box Should Be  testing

Tag is taken off the reference in the tags box
    Add Article With Tags  First  java  testing
    Add Article With Tags  Second  testing
    Open Tags Box  First
    Click  [aria-label="remove the tag java"]
    Get Element States  id=tags-box  contains  visible
    Tags In The Box Should Be  testing
    # java was on no other reference, so it is gone from the suggestions too
    Get Element Count  id=tag-suggestions >> option[value="java"]  ==  0

Edit form shows the tags and saves the changes
    Add Article With Tags  Clean Code  java  testing
    Open Reference  Clean Code
    Click  id=edit
    Get Text  id=tag-editor >> .tag-name-box >> nth=0  *=  java
    Click  id=tag-editor >> [aria-label="remove the tag java"]
    Click  id=add-form-tag
    Type Text  id=new-form-tag  kotlin
    Keyboard Key  press  Enter
    Click  id=save
    Click  id=cancel
    Click  id=show-tags
    Tags In The Box Should Be  kotlin  testing

Tag that is not used anywhere is gone after the reference is deleted
    Add Article With Tags  First  java
    Add Article With Tags  Second  testing
    Open Reference  First
    Handle Future Dialogs  action=accept
    Click  id=delete
    Get Text  .flash  *=  deleted
    Go To  ${HOME_URL}/add
    Get Element Count  id=tag-suggestions >> option[value="java"]  ==  0
    Get Element Count  id=tag-suggestions >> option[value="testing"]  ==  1
