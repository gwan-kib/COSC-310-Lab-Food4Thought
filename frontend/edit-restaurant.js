// Manage the selected restaurant and its menu through the staff API. Preserve drafts
// and lock stale controls until a reload retrieves the saved menu.

import { requestJson } from "./api-client.js";
import { managementError, staffRequest, staffRestriction } from "./staff-session.js";
import { icon, setStatus, showAvailability } from "./ui.js";
import "./session-navigation.js";

const editForm = document.getElementById("edit-form");
const editFields = document.getElementById("edit-fields");
const editStatus = document.getElementById("edit-status");
const editErrors = document.getElementById("edit-errors");
const returnLink = document.getElementById("return-link");
const retryLoad = document.getElementById("retry-load");
const ordersLink = document.getElementById("manage-orders-link");
const menuPanel = document.getElementById("menu-management");
const menuList = document.getElementById("management-menu");
const menuFeedback = document.getElementById("availability-feedback");
const menuRecovery = document.getElementById("menu-recovery");
const accessFeedback = document.getElementById("edit-access");

const fieldLabels = { name: "Name", cuisine: "Cuisine", description: "Description" };
const editableFields = Object.fromEntries(
  Object.keys(fieldLabels).map(name => [name, editForm.elements.namedItem(name)])
);
const requestedId = new URLSearchParams(window.location.search).get("id");
const menuPath = "/restaurants/" + encodeURIComponent(requestedId) + "/menu";
const addItem = document.getElementById("add-menu-item");
const itemDialog = document.getElementById("item-dialog");
const itemForm = document.getElementById("item-form");
const itemFields = itemForm.querySelector("fieldset");
const itemError = document.getElementById("item-error");
const closeItem = document.getElementById("close-item");
const uncertainUpdate = "Could not confirm whether changes were saved. Check the restaurant details before trying again.";
let original = null;
let loading = false;
let saving = false;
let denied = "";

function updateAccess() {
  const restriction = denied || staffRestriction("restaurant_user", requestedId);
  accessFeedback.textContent = restriction;
  // Fulfillment reads saved orders independently of the current catalog.
  ordersLink.hidden = Boolean(restriction) || !requestedId;
  if (!ordersLink.hidden) ordersLink.href = "staff-orders.html?id=" + encodeURIComponent(requestedId);
  editFields.disabled = Boolean(restriction) || !original || saving;
  if (restriction) {
    addItem.hidden = true;
    for (const action of menuList.querySelectorAll("button")) action.hidden = true;
    if (itemDialog.open) {
      itemFields.disabled = true;
      itemError.textContent = restriction;
    }
  }
  return restriction;
}

function recordDenial(status) {
  if (status === 403) {
    denied = "Operation not permitted. Only a manager assigned to this restaurant can make changes.";
  }
  return updateAccess();
}

function clearFieldErrors() {
  editErrors.replaceChildren();
  for (const field of Object.values(editableFields)) {
    field.removeAttribute("aria-invalid");
    field.removeAttribute("aria-describedby");
  }
}

function showFieldErrors(details) {
  const heading = document.createElement("p");
  heading.textContent = "Please correct the following fields.";
  const list = document.createElement("ul");
  let firstInvalid = null;
  for (const detail of details) {
    const name = detail.loc?.[1];
    const field = Object.hasOwn(editableFields, name) ? editableFields[name] : null;
    const item = document.createElement("li");
    item.textContent = `${field ? fieldLabels[name] : "Form"}: ${detail.msg || "Invalid value."}`;
    if (field) {
      item.id = `${name}-edit-error`;
      field.setAttribute("aria-invalid", "true");
      field.setAttribute("aria-describedby", item.id);
      firstInvalid ||= field;
    }
    list.append(item);
  }
  editErrors.append(heading, list);
  return firstInvalid;
}

for (const [name, field] of Object.entries(editableFields)) {
  field.addEventListener("input", () => {
    if (field.getAttribute("aria-invalid") !== "true" || !field.value.trim()) return;
    field.removeAttribute("aria-invalid");
    field.removeAttribute("aria-describedby");
    document.getElementById(`${name}-edit-error`)?.remove();
    if (!editErrors.querySelector("li")) editErrors.replaceChildren();
  });
}

function validRestaurant(body) {
  return body && body.id === requestedId &&
    ["id", "name", "cuisine", "description"].every(
      key => typeof body[key] === "string" && body[key].length > 0
    );
}

function populateFields(restaurant) {
  for (const [name, field] of Object.entries(editableFields)) {
    field.value = restaurant[name];
  }
  // Browser controls can normalize the API text (e.g., CRLF or newlines).
  // Compare edits with what was actually displayed, not the raw API value.
  original = Object.fromEntries(
    Object.entries(editableFields).map(([name, field]) => [name, field.value])
  );
}

async function loadRestaurant() {
  if (loading || saving || !requestedId) return;
  loading = true;
  original = null;
  editFields.disabled = true;
  returnLink.hidden = true;
  retryLoad.hidden = true;
  clearFieldErrors();
  setStatus(editStatus, "Loading restaurant…", "loading");

  try {
    const { ok, status, body } = await requestJson(
      `/restaurants/${encodeURIComponent(requestedId)}`
    );
    if (!ok) {
      if (status === 404) throw new Error("That restaurant doesn't exist.");
      const detail = typeof body?.detail === "string" ? body.detail :
        `Request failed (HTTP ${status}).`;
      throw new Error(detail);
    }
    if (status !== 200 || !validRestaurant(body)) {
      throw new Error("The server returned unexpected restaurant data.");
    }

    populateFields(body);
    returnLink.href = `./#/restaurants/${encodeURIComponent(requestedId)}`;
    returnLink.hidden = false;
    updateAccess();
    editStatus.textContent = "";
    loadMenu();
  } catch (error) {
    editStatus.textContent = "";
    editErrors.textContent = `Could not load restaurant: ${error.message || "Could not reach the server."}`;
    retryLoad.hidden = false;
  } finally {
    loading = false;
  }
}

retryLoad.addEventListener("click", loadRestaurant);

editForm.addEventListener("submit", async event => {
  event.preventDefault();
  if (editFields.disabled || !editForm.reportValidity()) return;

  clearFieldErrors();
  // Sending an empty PATCH is invalid under the adopted API contract.
  const changes = Object.fromEntries(
    Object.entries(editableFields)
      .filter(([name, field]) => field.value !== original[name])
      .map(([name, field]) => [name, field.value])
  );
  if (Object.keys(changes).length === 0) {
    editStatus.textContent = "No changes to save.";
    return;
  }

  saving = true;
  editFields.disabled = true;
  editForm.setAttribute("aria-busy", "true");
  setStatus(editStatus, "Saving changes…", "loading");
  let focusAfter = null;

  try {
    const { ok, status, body } = await staffRequest(
      `/restaurants/${encodeURIComponent(requestedId)}`,
      {
        method: "PATCH",
        payload: changes,
      }
    );
    editStatus.textContent = "";
    if (!ok) {
      if (status === 422 && Array.isArray(body?.detail) && body.detail.length) {
        focusAfter = showFieldErrors(body.detail);
      } else {
        const detail = managementError(status, body);
        editErrors.textContent = `Could not save restaurant: ${detail}`;
        recordDenial(status);
      }
      return;
    }
    // The API owns whitespace normalization; JavaScript trim() differs from
    // Pydantic (including for U+0085). Trust the validated 200 response.
    if (status !== 200 || !validRestaurant(body)) {
      editErrors.textContent = uncertainUpdate;
      return;
    }

    populateFields(body);
    setStatus(editStatus, "Changes saved.", "success");
  } catch {
    editStatus.textContent = "";
    editErrors.textContent = uncertainUpdate;
  } finally {
    saving = false;
    updateAccess();
    editForm.removeAttribute("aria-busy");
    focusAfter?.focus();
  }
});

function itemValues() {
  const { name, description, price, available } = itemForm.elements;
  return { name: name.value, description: description.value, price: price.value, available: available.checked };
}

function validSavedItem(body, expectedId) {
  return body && typeof body.available === "boolean" &&
    ["id", "name", "description", "price"].every(key => typeof body[key] === "string" && body[key].length) &&
    (!expectedId || body.id === expectedId);
}

function showItemRejection(status, body) {
  if (status === 422 && Array.isArray(body?.detail)) {
    const errors = body.detail.map(error => (error.loc?.at(-1) || "Item") + ": " + error.msg);
    itemError.textContent = "Correct the following fields and save again. " + errors.join(" ");
  } else {
    itemError.textContent = managementError(status, body) + " Check the menu before trying again.";
  }
  itemFields.disabled = Boolean(recordDenial(status));
}

closeItem.addEventListener("click", () => itemDialog.close());
itemDialog.addEventListener("cancel", event => {
  if (closeItem.disabled) event.preventDefault();
});

function showMenuRecovery(message = "A menu change could not be confirmed. Reload this page and check the saved menu before retrying.") {
  menuRecovery.textContent = message;
  menuRecovery.hidden = false;
}

function openItemEditor(item, writeControls, onSaved) {
  if (updateAccess() || writeControls.some(button => button.disabled)) return;
  const fields = itemForm.elements;
  fields.name.value = item?.name ?? "";
  fields.description.value = item?.description ?? "";
  fields.price.value = item?.price ?? "";
  fields.available.checked = item?.available ?? true;
  const baseline = itemValues();
  itemError.textContent = "";
  itemFields.disabled = false;
  document.getElementById("item-heading").textContent = item ? "Edit menu item" : "Add menu item";
  itemForm.onsubmit = async event => {
    event.preventDefault();
    if (itemFields.disabled || updateAccess()) return;
    const values = itemValues();
    const payload = item ? Object.fromEntries(
      Object.entries(values).filter(([key, value]) => value !== baseline[key])
    ) : values;
    if (!Object.keys(payload).length) {
      itemDialog.close();
      setStatus(menuFeedback, "No changes to save.");
      return;
    }

    const itemsPath = menuPath + "/items";
    const url = item ? itemsPath + "/" + encodeURIComponent(item.id) : itemsPath;
    itemFields.disabled = true;
    closeItem.disabled = true;
    itemError.textContent = "";
    try {
      const { ok, status, body } = await staffRequest(url, { method: item ? "PATCH" : "POST", payload });
      // A gateway error can arrive after the backend has already saved the item.
      if (status >= 500) throw new Error("Unconfirmed menu write");
      if (!ok) {
        showItemRejection(status, body);
        return;
      }
      if (status !== (item ? 200 : 201) || !validSavedItem(body, item?.id)) {
        throw new Error("Unexpected saved item");
      }
      itemDialog.close();
      onSaved(body);
      setStatus(menuFeedback, "Menu item saved.", "success");
    } catch {
      // Keep this operation locked after the dialog closes. A fresh menu read
      // restores Add and rebuilds the rows from the server's saved values.
      for (const button of writeControls) button.disabled = true;
      showMenuRecovery();
      itemError.textContent = "Could not confirm the save. Close this form and reload the menu before trying again.";
    } finally {
      closeItem.disabled = false;
    }
  };
  itemDialog.showModal();
}

addItem.addEventListener("click", () => openItemEditor(null, [addItem], saved => {
  menuList.append(renderMenuItem(saved, Boolean(updateAccess())));
}));

function renderMenuItem(menuItem, readOnly) {
  const row = document.createElement("li");
  const name = document.createElement("strong");
  const controls = document.createElement("div");
  const availability = document.createElement("span");
  const action = document.createElement("button");
  const edit = document.createElement("button");
  const remove = document.createElement("button");
  const details = document.createElement("p");

  remove.type = "button";
  remove.textContent = "Remove";
  remove.hidden = readOnly;
  edit.type = "button";
  edit.textContent = "Edit";
  edit.hidden = readOnly;
  edit.addEventListener("click", () => openItemEditor(menuItem, [edit, action, remove], saved => {
    render(saved);
    edit.focus();
  }));
  controls.className = "management-menu-controls";
  action.type = "button";
  action.hidden = readOnly;
  function render(saved) {
    menuItem = saved;
    name.textContent = menuItem.name;
    details.textContent = menuItem.description + " · $" + menuItem.price;
    remove.setAttribute("aria-label", "Remove " + menuItem.name);
    edit.setAttribute("aria-label", "Edit " + menuItem.name);
    showAvailability(availability, menuItem.available);
    const label = menuItem.available ? "Mark unavailable" : "Mark available";
    action.replaceChildren(icon(menuItem.available ? "block" : "check_circle"), label);
    action.setAttribute("aria-label", action.textContent + " for " + menuItem.name);
  }
  render(menuItem);

  function setControlsDisabled(disabled) {
    edit.disabled = disabled;
    action.disabled = disabled;
    remove.disabled = disabled;
  }

  action.addEventListener("click", async () => {
    if (action.disabled || updateAccess()) return;
    setControlsDisabled(true);
    setStatus(menuFeedback, "Saving availability.", "loading");
    const uncertain = "Could not confirm availability. Reload the menu before trying again.";
    try {
      const response = await staffRequest(menuPath + "/items/" + encodeURIComponent(menuItem.id), {
        method: "PATCH", payload: { available: !menuItem.available },
      });
      if (response.status >= 500) throw new Error(uncertain);
      if (!response.ok) {
        setStatus(menuFeedback, managementError(response.status, response.body), "error");
        recordDenial(response.status);
        setControlsDisabled(false);
        return;
      }
      const item = response.body;
      if (response.status !== 200 || !validSavedItem(item, menuItem.id)) {
        throw new Error(uncertain);
      }
      render(item);
      setControlsDisabled(false);
      if (document.activeElement === document.body) action.focus();
      setStatus(menuFeedback, "Availability saved.", "success");
    } catch {
      // A write may have reached the server before the response failed.
      setStatus(menuFeedback, uncertain, "error");
      showMenuRecovery();
    }
  });
  remove.addEventListener("click", async () => {
    if (remove.disabled || updateAccess()) return;
    const message = "Remove " + menuItem.name + " from the menu? Customers will no longer be able to order it.";
    if (!window.confirm(message)) return;
    setControlsDisabled(true);
    setStatus(menuFeedback, "Removing menu item.", "loading");
    try {
      const response = await staffRequest(menuPath + "/items/" + encodeURIComponent(menuItem.id), { method: "DELETE" });
      if (response.status === 204) {
        row.remove();
        addItem.focus();
        setStatus(menuFeedback, menuItem.name + " removed from the menu.", "success");
      } else if (response.status === 404) {
        setStatus(menuFeedback, menuItem.name + " is no longer on this menu.", "error");
        showMenuRecovery("Reload this page to see the current menu before making changes to this item.");
      } else if (!response.ok && response.status < 500) {
        setStatus(menuFeedback, managementError(response.status, response.body), "error");
        recordDenial(response.status);
        setControlsDisabled(false);
      } else {
        throw new Error("Unconfirmed removal");
      }
    } catch {
      setStatus(menuFeedback, "Could not confirm removal.", "error");
      showMenuRecovery();
    }
  });
  controls.append(availability, edit, action, remove);
  row.append(name, details, controls);
  return row;
}

async function loadMenu() {
  menuPanel.hidden = false;
  setStatus(menuFeedback, "Loading menu.", "loading");
  try {
    const { ok, body } = await requestJson(menuPath);
    if (!ok || !Array.isArray(body?.items)) {
      throw new Error(typeof body?.detail === "string" ? body.detail : "The menu could not be read.");
    }
    const readOnly = Boolean(updateAccess());
    menuList.replaceChildren(...body.items.map(item => renderMenuItem(item, readOnly)));
    addItem.disabled = false;
    addItem.hidden = readOnly;
    menuRecovery.hidden = true;
    setStatus(menuFeedback, body.items.length ? "" : "This restaurant has no menu items yet.", "empty");
  } catch (error) {
    setStatus(menuFeedback, "Could not load the menu: " + error.message, "error");
  }
}

const restriction = updateAccess();
if (requestedId) {
  loadRestaurant();
} else if (!restriction) {
  editErrors.textContent = "Select a restaurant from Browse restaurants before editing.";
}
