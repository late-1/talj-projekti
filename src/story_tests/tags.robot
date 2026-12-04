*** Settings ***
Documentation  US#54 Tags: the user can add tags to references and list the references by a tag.
...  Acceptance criteria:
...  1. Tags are added on the add and edit pages and in the tags box of the reference page with the + button.
...  2. Tags are saved in lower case. + and a comma are not accepted in a tag.
...  3. In the list, the tags of a reference are on the right next to the checkbox on the lowest line of the details, the most common first. If they do not all fit, ... is shown.
...  4. Clicking a tag lists every reference that has the tag.
...  5. On the reference page, the tags button opens a box with every tag of the reference.
...  6. A tag can be removed from a reference. A tag is gone when no reference has it anymore.
...
...  US#83 All tags: the user sees every tag in the list and can list the references by them.
...  Acceptance criteria:
...  1. Below the search field on the left there is an all tags button, on the line of advanced.
...  2. The button opens a box with every tag of the user in the same order as in the list, without +, on top of the list without moving it.
...  3. The box ends a little before select all. On a narrow screen it is as wide as the search form.
...  4. Clicking a tag in the box lists every reference that has the tag.
...  5. The field at the top of the box filters the tags. × empties the field and shows every tag. If no tag matches, "no matching tags" is shown.
...  6. The box closes with the button and Esc, but not with a click outside it.
...
...  US#88 Tags for the selected references: the user can add tags to every selected reference at once.
...  Acceptance criteria:
...  1. Between select all and create .bib there is an add tags button. It is grey while no reference is selected.
...  2. The button opens a box as wide as the four buttons a little below them, on top of the list without moving it. The field of a new tag is open and ready for writing.
...  3. Tags are written in the box as on the add page, and save adds them to every selected reference. The earlier tags of the references stay.
...  4. If a tag is not valid, no tag is given or a reference would get too many tags, nothing is added and an error is shown.
...  5. After saving, the list returns to the same search.
...  6. The box closes with the button and Esc, and when no reference is selected anymore, but not with a click outside it.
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

Text Line Of
    [Arguments]  ${selector}
    # the left side and the bottom of the text itself, not of the box around it
    ${line}=  Evaluate JavaScript  ${selector}
    ...  (element) => { const range = document.createRange();
    ...  range.selectNodeContents(element.firstChild);
    ...  const box = range.getBoundingClientRect(); return {left: box.left, bottom: box.bottom}; }
    RETURN  ${line}

All Tags Should Be On The Line Of Advanced
    ${all}=  Text Line Of  id=all-tags >> summary
    ${advanced}=  Text Line Of  id=advanced >> summary
    Should Be True  abs(${all}[bottom] - ${advanced}[bottom]) < 0.5
    # the left side is where the example text of the search field starts
    ${example}=  Evaluate JavaScript  id=query
    ...  (field) => { const style = getComputedStyle(field);
    ...  return field.getBoundingClientRect().left + parseFloat(style.borderLeftWidth)
    ...  + parseFloat(style.paddingLeft); }
    Should Be True  abs(${all}[left] - ${example}) < 0.5

Buttons Below All Tags Should Not Show Partly
    # each button below the box is either covered by it or wholly below it
    ${partly}=  Evaluate JavaScript  id=all-tags-box
    ...  (box) => { const bottom = box.getBoundingClientRect().bottom;
    ...  return Array.from(document.querySelectorAll(".search-form .button, .search-form #delete-selected"))
    ...  .map((button) => button.getBoundingClientRect())
    ...  .filter((rect) => rect.top < bottom && bottom < rect.bottom).length; }
    Should Be Equal As Integers  ${partly}  0

All Tags Box Should End Before Select All
    # the right side a little (1rem) before select all, the left side on the left of the form
    ${box}=  Get BoundingBox  id=all-tags-box
    ${select}=  Get BoundingBox  id=select-all
    ${form}=  Get BoundingBox  .search-form
    ${gap}=  Evaluate  ${select}[x] - (${box}[x] + ${box}[width])
    Should Be True  12 <= ${gap} <= 20
    Should Be True  abs(${box}[x] - ${form}[x]) < 0.5

All Tags Box Should Be As Wide As The Form
    ${box}=  Get BoundingBox  id=all-tags-box
    ${form}=  Get BoundingBox  .search-form
    Should Be True  abs(${box}[x] - ${form}[x]) < 0.5
    Should Be True  abs(${box}[width] - ${form}[width]) < 0.5

Visible Tags In All Tags
    ${texts}=  Evaluate JavaScript  id=all-tags-box
    ...  (box) => Array.from(box.querySelectorAll(".tag"))
    ...  .filter((tag) => tag.getClientRects().length > 0).map((tag) => tag.innerText.trim())
    RETURN  ${texts}

Visible Tags In All Tags Should Be
    [Arguments]  @{expected}
    ${texts}=  Visible Tags In All Tags
    Lists Should Be Equal  ${texts}  ${expected}

Open All Tags
    Add References With Tags
    Go To  ${HOME_URL}/references
    Click  id=all-tags >> summary
    Get Element States  id=all-tags-box  contains  visible
    # the field gets the focus on the toggle event, a moment after the click;
    # the keys pressed before it would go to the button (Enter closes the box)
    Get Element States  id=tag-filter  contains  focused

Select Reference
    [Arguments]  ${index}
    Check Checkbox  .reference-select >> nth=${index}

Add Tag In The Add Tags Box
    [Arguments]  ${tag}
    # the field is open when the box opens; after a tag, + opens it again
    ${states}=  Get Element States  id=add-selected-tag
    IF  'visible' in $states
        Click  id=add-selected-tag
    END
    Type Text  id=new-selected-tag  ${tag}
    Keyboard Key  press  Enter

Add Tags Box Should Be Below The Buttons
    # as wide as select all, add tags, create .bib and delete, a little below them
    ${place}=  Evaluate JavaScript  id=add-tags-box
    ...  (box) => { const rects = ["select-all", "add-tags", "create-bib", "delete-selected"]
    ...  .map((id) => document.getElementById(id).getBoundingClientRect());
    ...  const rect = box.getBoundingClientRect();
    ...  return {left: rect.left - Math.min(...rects.map((r) => r.left)),
    ...  right: rect.right - Math.max(...rects.map((r) => r.right)),
    ...  gap: rect.top - Math.max(...rects.map((r) => r.bottom))}; }
    Should Be True  abs(${place}[left]) < 0.5 and abs(${place}[right]) < 0.5
    Should Be True  4 <= ${place}[gap] <= 12

Add References With Tags
    Add Article With Tags  Clean Code  testing  agile  java
    Add Article With Tags  Refactoring  testing  java
    Add Article With Tags  Patterns  testing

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
    # the + of the list is only in the add tags box, not with the tags of the references
    Get Element Count  .reference-item >> .tag-add  ==  0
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

All tags is below the search field on the line of advanced
    Add References With Tags
    Go To  ${HOME_URL}/references
    Get Text  id=all-tags >> summary  ==  all tags
    All Tags Should Be On The Line Of Advanced
    Get Element States  id=all-tags-box  contains  hidden
    # the same button as tags on the page of a reference
    ${border}=  Evaluate JavaScript  id=all-tags >> summary
    ...  (summary) => getComputedStyle(summary, "::after").borderRightWidth
    Should Be Equal  ${border}  1px

All tags is on the line of advanced on a narrow screen
    Add References With Tags
    Set Viewport Size  360  740
    Go To  ${HOME_URL}/references
    All Tags Should Be On The Line Of Advanced
    [Teardown]  Set Viewport Size  1280  720

All tags opens a box over the list without moving it
    Add References With Tags
    Go To  ${HOME_URL}/references
    ${before}=  Get BoundingBox  .reference-item >> nth=0
    Click  id=all-tags >> summary
    Get Element States  id=all-tags-box  contains  visible
    Get Style  id=all-tags >> summary  text-decoration-line  ==  underline
    ${texts}=  Texts Of  id=all-tags-box >> .tag
    ${expected}=  Create List  testing  java  agile
    Lists Should Be Equal  ${texts}  ${expected}
    Get Element Count  id=all-tags-box >> .tag-add  ==  0
    ${after}=  Get BoundingBox  .reference-item >> nth=0
    Should Be Equal  ${before}  ${after}
    # below advanced, ending a little before select all
    ${box}=  Get BoundingBox  id=all-tags-box
    ${advanced}=  Get BoundingBox  id=advanced >> summary
    Should Be True  ${advanced}[y] + ${advanced}[height] < ${box}[y]
    Wait Until Keyword Succeeds  2s  0.1s  All Tags Box Should End Before Select All
    # the box is on top of what is below it
    ${on_top}=  Evaluate JavaScript  id=all-tags-box
    ...  (box) => { const rect = box.getBoundingClientRect();
    ...  return box.contains(document.elementFromPoint(rect.right - 5, rect.bottom - 5)); }
    Should Be True  ${on_top}

Escape and the button close all tags but a click outside does not
    Add References With Tags
    Go To  ${HOME_URL}/references
    Click  id=all-tags >> summary
    Keyboard Key  press  Escape
    Get Element States  id=all-tags-box  contains  hidden
    Click  id=all-tags >> summary
    Click  id=query
    Get Element States  id=all-tags-box  contains  visible
    Click  id=all-tags >> summary
    Get Element States  id=all-tags-box  contains  hidden

Clicking a tag in all tags lists the references that have it
    Add References With Tags
    Go To  ${HOME_URL}/references
    Click  id=all-tags >> summary
    Click  id=all-tags-box >> text=java
    Get Url  ==  ${HOME_URL}/references?tag=java
    ${titles}=  Texts Of  .reference-title
    ${expected}=  Create List  Refactoring  Clean Code
    Lists Should Be Equal  ${titles}  ${expected}
    # the box still has every tag
    Click  id=all-tags >> summary
    ${texts}=  Texts Of  id=all-tags-box >> .tag
    Length Should Be  ${texts}  3

Buttons below all tags do not show partly under the box
    Add References With Tags
    Go To  ${HOME_URL}/references
    Click  id=all-tags >> summary
    # the box is fitted on the toggle event, which comes a moment after the click
    Wait Until Keyword Succeeds  2s  0.1s  Buttons Below All Tags Should Not Show Partly
    Set Viewport Size  360  740
    # on a narrow screen the box is as wide as the form and select all is under it
    Wait Until Keyword Succeeds  2s  0.1s  All Tags Box Should Be As Wide As The Form
    Wait Until Keyword Succeeds  2s  0.1s  Buttons Below All Tags Should Not Show Partly
    ${box}=  Get BoundingBox  id=all-tags-box
    ${select}=  Get BoundingBox  id=select-all
    Should Be True  ${select}[y] + ${select}[height] <= ${box}[y] + ${box}[height] + 0.5
    [Teardown]  Set Viewport Size  1280  720

All tags and add tags open at the same time are not on top of each other
    Add Article With Tags  Many Tags  @{MANY_TAGS}
    Add References With Tags
    Go To  ${HOME_URL}/references
    Select Reference  0
    Click  id=add-tags
    Click  id=all-tags >> summary
    Get Element States  id=add-tags-box  contains  visible
    Get Element States  id=all-tags-box  contains  visible
    Wait Until Keyword Succeeds  2s  0.1s  All Tags Box Should End Before Select All
    ${all}=  Get BoundingBox  id=all-tags-box
    ${add}=  Get BoundingBox  id=add-tags-box
    # the box of many tags reaches below the buttons, beside the add tags box
    Should Be True  ${all}[y] + ${all}[height] > ${add}[y]
    ${gap}=  Evaluate  ${add}[x] - (${all}[x] + ${all}[width])
    Should Be True  12 <= ${gap} <= 20

The field of all tags filters the tags
    Open All Tags
    # the field is at the top, ready for writing, and has no × while it is empty
    Get Element States  id=tag-filter  contains  visible  focused
    Get Attribute  id=tag-filter  placeholder  ==  filter tags
    Get Element States  id=clear-tag-filter  contains  hidden
    ${field}=  Get BoundingBox  id=tag-filter
    ${first}=  Get BoundingBox  id=all-tags-box >> .tag >> nth=0
    Should Be True  ${field}[y] + ${field}[height] <= ${first}[y]
    Keyboard Input  type  a
    Visible Tags In All Tags Should Be  java  agile
    Get Element States  id=clear-tag-filter  contains  visible
    Keyboard Input  type  V
    Visible Tags In All Tags Should Be  java
    Get Element States  id=no-matching-tags  contains  hidden
    # × is in the right side of the field
    ${clear}=  Get BoundingBox  id=clear-tag-filter
    Should Be True  ${field}[x] + ${field}[width] - 40 < ${clear}[x]
    Should Be True  ${clear}[x] + ${clear}[width] <= ${field}[x] + ${field}[width]
    Should Be True  ${field}[y] <= ${clear}[y]
    Should Be True  ${clear}[y] + ${clear}[height] <= ${field}[y] + ${field}[height]

Clearing the field of all tags shows every tag
    Open All Tags
    Fill Text  id=tag-filter  zz
    Visible Tags In All Tags Should Be
    Get Text  id=no-matching-tags  ==  no matching tags
    Get Element States  id=no-matching-tags  contains  visible
    Click  id=clear-tag-filter
    Get Text  id=tag-filter  ==  ${EMPTY}
    Get Element States  id=tag-filter  contains  focused
    Visible Tags In All Tags Should Be  testing  java  agile
    Get Element States  id=no-matching-tags  contains  hidden
    Get Element States  id=clear-tag-filter  contains  hidden
    # emptying the field by hand also shows every tag
    Keyboard Input  type  te
    Visible Tags In All Tags Should Be  testing
    Keyboard Key  press  Backspace
    Keyboard Key  press  Backspace
    Visible Tags In All Tags Should Be  testing  java  agile
    Get Element States  id=clear-tag-filter  contains  hidden

Enter in the field of all tags does not search
    Open All Tags
    Keyboard Input  type  java
    Keyboard Key  press  Enter
    Get Url  ==  ${HOME_URL}/references
    Get Element States  id=all-tags-box  contains  visible
    Visible Tags In All Tags Should Be  java

Add tags is between select all and create .bib and grey without a selection
    Add References With Tags
    Go To  ${HOME_URL}/references
    ${select}=  Get BoundingBox  id=select-all
    ${add}=  Get BoundingBox  id=add-tags
    ${bib}=  Get BoundingBox  id=create-bib
    Should Be True  ${select}[x] + ${select}[width] < ${add}[x]
    Should Be True  ${add}[x] + ${add}[width] < ${bib}[x]
    Should Be True  abs(${select}[y] - ${add}[y]) < 0.5 and abs(${add}[y] - ${bib}[y]) < 0.5
    Get Text  id=add-tags  ==  add tags
    # grey like delete while nothing is selected
    Get Element States  id=add-tags  contains  disabled
    ${grey}=  Get Style  id=delete-selected  color
    Get Style  id=add-tags  color  ==  ${grey}
    Select Reference  0
    Get Element States  id=add-tags  contains  enabled
    Uncheck Checkbox  .reference-select >> nth=0
    Get Element States  id=add-tags  contains  disabled

Add tags box is as wide as the buttons and fits above the first reference
    Add References With Tags
    Go To  ${HOME_URL}/references
    Select Reference  0
    Click  id=add-tags
    Get Element States  id=add-tags-box  contains  visible
    Get Attribute  id=add-tags  aria-expanded  ==  true
    # the field of a new tag is open and ready for writing
    Get Element States  id=new-selected-tag  contains  visible  focused
    Get Element States  id=add-selected-tag  contains  hidden
    Add Tags Box Should Be Below The Buttons
    # one row leaves a margin to the first reference and does not cover the number of references
    ${box}=  Get BoundingBox  id=add-tags-box
    ${first}=  Get BoundingBox  .reference-item >> nth=0
    Should Be True  4 <= ${first}[y] - ${box}[y] - ${box}[height] <= 16
    ${count}=  Evaluate JavaScript  .reference-count
    ...  (count) => { const range = document.createRange(); range.selectNodeContents(count);
    ...  return range.getBoundingClientRect().right; }
    Should Be True  ${count} < ${box}[x]
    # the field and save are on the same row, save on the right
    ${plus}=  Get BoundingBox  id=new-selected-tag-box
    ${save}=  Get BoundingBox  id=save-tags
    Should Be True  abs(${plus}[y] - ${save}[y]) < 1
    Should Be True  abs(${box}[x] + ${box}[width] - ${save}[x] - ${save}[width]) < 20

Many tags make the add tags box grow over the first reference without moving it
    Add References With Tags
    Go To  ${HOME_URL}/references
    ${before}=  Get BoundingBox  .reference-item >> nth=0
    Select Reference  0
    Click  id=add-tags
    ${top}=  Get BoundingBox  id=add-tags-box
    FOR  ${tag}  IN  @{MANY_TAGS}
        Add Tag In The Add Tags Box  ${tag}
    END
    ${box}=  Get BoundingBox  id=add-tags-box
    Should Be Equal  ${box}[y]  ${top}[y]
    Should Be True  ${box}[y] + ${box}[height] > ${before}[y] + 20
    ${after}=  Get BoundingBox  .reference-item >> nth=0
    Should Be Equal  ${before}  ${after}
    ${on_top}=  Evaluate JavaScript  id=add-tags-box
    ...  (box) => { const rect = box.getBoundingClientRect();
    ...  return box.contains(document.elementFromPoint(rect.left + 5, rect.bottom - 5)); }
    Should Be True  ${on_top}

Tags written in the add tags box are added to the selected references
    Add References With Tags
    Go To  ${HOME_URL}/references
    Select Reference  0
    Select Reference  1
    Click  id=add-tags
    Add Tag In The Add Tags Box  Kotlin
    Add Tag In The Add Tags Box  wrong
    # × takes a tag away without closing the box
    Click  id=selected-tag-editor >> .tag-name-box >> nth=1 >> .tag-remove
    Get Element States  id=add-tags-box  contains  visible
    Get Element Count  id=selected-tag-editor >> .tag-name-box  ==  1
    Get Text  id=selected-tag-editor >> .tag-name-box  *=  kotlin
    # a tag that is written but not added with Enter is saved too
    Click  id=add-selected-tag
    Get Element States  id=new-selected-tag  contains  focused
    Type Text  id=new-selected-tag  scala
    Click  id=save-tags
    Get Text  .flash  ==  Tags added to 2 references
    ${first}=  Visible Tags On The List  0
    ${second}=  Visible Tags On The List  1
    ${third}=  Visible Tags On The List  2
    List Should Contain Value  ${first}  kotlin
    List Should Contain Value  ${first}  scala
    List Should Contain Value  ${second}  kotlin
    List Should Contain Value  ${second}  scala
    List Should Not Contain Value  ${third}  kotlin
    # nothing is selected after saving
    Get Element States  id=add-tags  contains  disabled

Escape and the button close the add tags box but a click outside does not
    Add References With Tags
    Go To  ${HOME_URL}/references
    Select Reference  0
    Click  id=add-tags
    # Esc first closes the field of a new tag, which is open at first, then the box
    Get Element States  id=new-selected-tag  contains  focused
    Keyboard Key  press  Escape
    Get Element States  id=add-selected-tag  contains  visible
    Get Element States  id=add-tags-box  contains  visible
    Keyboard Key  press  Escape
    Get Element States  id=add-tags-box  contains  hidden
    Get Attribute  id=add-tags  aria-expanded  ==  false
    Click  id=add-tags
    Get Element States  id=new-selected-tag  contains  visible  focused
    Click With Options  .reference-count  left  position_x=5  position_y=5
    Get Element States  id=add-tags-box  contains  visible
    Click  id=query
    Get Element States  id=add-tags-box  contains  visible
    # the button closes the box, and the field that was left open is ready for writing again
    Click  id=add-tags
    Get Element States  id=add-tags-box  contains  hidden
    Get Attribute  id=add-tags  aria-expanded  ==  false
    Click  id=add-tags
    Get Element States  id=new-selected-tag  contains  visible  focused

Add tags box is below the buttons on a narrow screen
    Add References With Tags
    Set Viewport Size  360  740
    Go To  ${HOME_URL}/references
    Select Reference  0
    Click  id=add-tags
    Add Tags Box Should Be Below The Buttons
    ${box}=  Get BoundingBox  id=add-tags-box
    ${first}=  Get BoundingBox  .reference-item >> nth=0
    Should Be True  ${box}[y] + ${box}[height] < ${first}[y]
    [Teardown]  Set Viewport Size  1280  720
