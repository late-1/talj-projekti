// Adding tags with the + button, which looks like a tag. + opens a field for
// one new tag, and Enter adds it, closes the field and shows + again.
//
// In the tags box of the BibTeX page, Enter sends the tag. In the add and
// edit forms and in the add tags box of the list, the tags of the
// comma-separated field are shown as boxes
// instead: each has a button that takes it away, and the tag added with +
// becomes a new box. The comma-separated field is kept up to date and
// hidden; it is what the form sends.
// The field is in a box like a tag, and its × closes it without adding
// anything and shows + again; so do Escape and Enter in an empty field.
// The field is not closed when it loses focus: closing it would move the
// content below it, and a click on the button below (add reference, save)
// could miss the button.
(function () {
  const MAX_LENGTH = 30;

  function normalize(name) {
    return name.trim().split(/\s+/).join(" ").toLowerCase();
  }

  // the box of the new tag (its field and ×) replaces + while it is open
  function openWith(addButton, box, onAdd) {
    const input = box.querySelector(".tag-input");
    const cancel = box.querySelector(".tag-cancel");

    function close() {
      input.value = "";
      input.setCustomValidity("");
      box.hidden = true;
      addButton.hidden = false;
      addButton.focus();
    }

    addButton.addEventListener("click", function () {
      addButton.hidden = true;
      box.hidden = false;
      input.focus();
    });

    cancel.addEventListener("click", close);

    input.addEventListener("input", function () {
      input.setCustomValidity("");
    });

    input.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        event.preventDefault();
        close();
      } else if (event.key === "Enter") {
        event.preventDefault();
        const name = normalize(input.value);
        if (!name) {
          close();
        } else if (name === "+") {
          input.setCustomValidity('"+" cannot be used as a tag');
          input.reportValidity();
        } else if (name.indexOf(",") !== -1) {
          input.setCustomValidity("Tag cannot contain a comma");
          input.reportValidity();
        } else {
          // the tags box sends the form and needs the value as it is
          if (onAdd(name) !== false) {
            close();
          }
        }
      }
    });
    return input;
  }

  // the tags box of the BibTeX page: the tag is sent to the server
  const boxButton = document.getElementById("add-tag");
  const newTagBox = document.getElementById("new-tag-box");
  if (boxButton && newTagBox) {
    const boxInput = openWith(boxButton, newTagBox, function () {
      boxInput.form.submit();
      return false;
    });
  }

  // A field of tags separated by commas, shown as boxes: each has a button
  // that takes it away, and + adds a new box. The field is kept up to date
  // and hidden; it is what the form sends. The ids of the parts start with
  // the given name: add-<name>-tag, new-<name>-tag-box, new-<name>-tag and
  // cancel-new-<name>-tag.
  function tagEditor(field, options) {
    const name = options.name;
    let tags = [];
    field.value.split(",").map(normalize).forEach(function (tag) {
      if (tag && tags.indexOf(tag) === -1) {
        tags.push(tag);
      }
    });

    const editor = document.createElement("span");
    editor.className = "tag-editor";
    editor.id = options.editorId;

    const addButton = document.createElement("button");
    addButton.type = "button";
    addButton.className = "tag tag-add";
    addButton.id = "add-" + name + "-tag";
    addButton.textContent = "+";
    addButton.setAttribute("aria-label", "add a tag");

    const newTag = document.createElement("span");
    newTag.className = "tag tag-new";
    newTag.id = "new-" + name + "-tag-box";
    newTag.hidden = true;

    const input = document.createElement("input");
    input.type = "text";
    input.className = "tag-input";
    input.id = "new-" + name + "-tag";
    input.maxLength = MAX_LENGTH;
    input.setAttribute("list", "tag-suggestions");
    input.setAttribute("aria-label", "new tag");

    const cancel = document.createElement("button");
    cancel.type = "button";
    cancel.className = "tag-remove tag-cancel";
    cancel.id = "cancel-new-" + name + "-tag";
    cancel.textContent = "×";
    cancel.setAttribute("aria-label", "cancel the new tag");

    newTag.appendChild(input);
    newTag.appendChild(cancel);

    function render() {
      field.value = tags.join(", ");
      editor.querySelectorAll(".tag-name-box").forEach(function (box) {
        box.remove();
      });
      tags.forEach(function (tag) {
        const box = document.createElement("span");
        box.className = "tag tag-name-box";
        box.textContent = tag;
        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "tag-remove";
        remove.textContent = "×";
        remove.setAttribute("aria-label", "remove the tag " + tag);
        remove.addEventListener("click", function () {
          tags = tags.filter(function (other) {
            return other !== tag;
          });
          render();
          addButton.focus();
        });
        box.appendChild(remove);
        editor.insertBefore(box, addButton);
      });
    }

    const addTag = function (tag) {
      if (tags.indexOf(tag) === -1) {
        tags.push(tag);
        render();
      }
    };

    editor.appendChild(addButton);
    editor.appendChild(newTag);
    openWith(addButton, newTag, addTag);

    // the comma-separated field (and its hint) are replaced by the boxes
    field.hidden = true;
    options.hide.forEach(function (element) {
      element.hidden = true;
    });
    options.label.htmlFor = input.id;
    options.place(editor);
    render();

    // a tag that was written but not yet added goes with the form
    field.form.addEventListener("submit", function () {
      const tag = normalize(input.value);
      if (tag && tag !== "+") {
        addTag(tag);
      }
    });
  }

  // the add and edit forms
  const field = document.getElementById("tags");
  const paragraph = document.getElementById("tags-field");
  if (field && paragraph) {
    tagEditor(field, {
      name: "form",
      editorId: "tag-editor",
      hide: [document.getElementById("tags-hint")],
      label: paragraph.querySelector("label"),
      place: function (editor) {
        paragraph.appendChild(editor);
      },
    });
  }

  // the add tags box of the list: the tags for the selected references
  const selectedField = document.getElementById("selected-tags");
  const saveTags = document.getElementById("save-tags");
  if (selectedField && saveTags) {
    tagEditor(selectedField, {
      name: "selected",
      editorId: "selected-tag-editor",
      hide: [],
      label: document.querySelector('label[for="selected-tags"]'),
      place: function (editor) {
        saveTags.parentNode.insertBefore(editor, saveTags);
      },
    });
  }
})();
