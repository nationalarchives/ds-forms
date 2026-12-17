import { test, expect } from "../fixtures";
import validateHtml from "../lib/validate-html.ts";
import { longString } from "../lib/utils.ts";
import checkAccessibility from "../lib/check-accessibility.ts";

const errors = {
  titleTooLong: /Title must be 1,000 characters or fewer/,
  emptyFirstName: /Enter your first name/,
  emptyLastName: /Enter your last name/,
  firstNameTooLong: /First name must be 1,000 characters or fewer/,
  lastNameTooLong: /Last name must be 1,000 characters or fewer/,
  emptyEmail: /Enter an email address/,
  emailTooLong: /Email must be 1,000 characters or fewer/,
  invalidEmail:
    /Enter an email address in the correct format, like name@example.com/,
  emptyReason: /Select a reason for contact/,
  invalidReason: /Select a reason for contact/,
  emptyEnquiry: /Enter details of your enquiry/,
  enquiryTooLong: /Enquiry must be 100,000 characters or fewer/,
  additionalTooLong:
    /Order number or catalogue reference must be 100 characters or fewer/,
};

test("validate HTML and check accessibility", async ({ page }) => {
  await page.goto("/contact-us/your-views/");
  await checkAccessibility(page);
});

test("empty data", async ({ page }) => {
  await page.goto("/contact-us/your-views/");

  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator("main")).toHaveText(/There is a problem/);
  await expect(page.locator("main")).toHaveText(errors.emptyFirstName);
  await expect(page.locator("main")).toHaveText(errors.emptyLastName);
  await expect(page.locator("main")).toHaveText(errors.emptyEmail);
  await expect(page.locator("main")).toHaveText(errors.emptyReason);
  await expect(page.locator("main")).toHaveText(errors.emptyEnquiry);
  await checkAccessibility(page);

  await page.goto("/contact-us/your-views/complete/");
  await expect(page).toHaveURL(/\/contact-us\/your-views\//);
});

test("invalid data", async ({ page }) => {
  await page.goto("/contact-us/your-views/");

  await page.getByLabel("Title").fill(longString(1001));
  await page.getByLabel("First name").fill(longString(1001));
  await page.getByLabel("Last name").fill(longString(1001));
  await page.getByLabel("Email").fill(longString(1001));
  await page.getByLabel("Your enquiry").fill(longString(100001));
  await page
    .getByLabel("Order number or catalogue reference (optional)")
    .fill(longString(101));
  await page.getByRole("button", { name: "Submit" }).click();

  await expect(page.locator("main")).toHaveText(/There is a problem/);
  await expect(page.locator("main")).toHaveText(errors.titleTooLong);
  await expect(page.locator("main")).toHaveText(errors.firstNameTooLong);
  await expect(page.locator("main")).toHaveText(errors.lastNameTooLong);
  await expect(page.locator("main")).toHaveText(errors.emailTooLong);
  await expect(page.locator("main")).toHaveText(errors.enquiryTooLong);
  await expect(page.locator("main")).toHaveText(errors.additionalTooLong);

  await page.getByLabel("Email").fill("foobar");
  await page
    .getByRole("group", {
      name: "Reason for contact",
    })
    .evaluate((el, newRadio) => {
      el.innerHTML += newRadio;
    }, `<label><input type="radio" name="reason_for_contact" value="foobar">foobar</label>`);
  await page.getByLabel("foobar").check();
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator("main")).toHaveText(errors.invalidEmail);
  await expect(page.locator("main")).toHaveText(errors.invalidReason);
});

test("complete", async ({ page }) => {
  await page.goto("/contact-us/your-views/");

  await page.getByLabel("Title").fill("Mr");
  await page.getByLabel("First name").fill("Joe");
  await page.getByLabel("Last name").fill("Bloggs");
  await page.getByLabel("Email").fill("test@example.com");
  await page.getByLabel("Suggestion or comment").check();
  await page.getByLabel("Your enquiry").fill("Good");
  await page.getByRole("button", { name: "Submit" }).click();
  await validateHtml(page /*, { "valid-id": ["error", { relaxed: true }] }*/);
  await checkAccessibility(page);
  await expect(page.locator("main")).toHaveText(/Your form was submitted/);
  await expect(
    page.getByRole("link", { name: "Contact us again" }),
  ).toBeVisible();

  await page.goto("/contact-us/your-views/");
  await expect(page).toHaveURL(/\/contact-us\/your-views\/complete\//);

  await page.getByRole("link", { name: "Contact us again" }).click();
  await expect(page).toHaveURL(/\/contact-us\/your-views\//);
  await expect(page.locator("main")).not.toHaveText(/Your form was submitted/);

  await page.goto("http://localhost:65512");
  await page.waitForTimeout(1000);
  await expect(page.locator("#content")).toHaveText(
    /Subject: \? FOI DIRECT VXGA/,
  );
  await expect(page.locator("#content")).toHaveText(
    /From: noreply@nationalarchives.gov.uk/,
  );
  await expect(page.locator("#content")).toHaveText(
    /To: webmaster@nationalarchives.gov.uk/,
  );
  await expect(page.locator("#content")).toHaveText(/<title>Mr<\/title>/);
  await expect(page.locator("#content")).toHaveText(
    /<first_name>Joe<\/first_name>/,
  );
  await expect(page.locator("#content")).toHaveText(
    /<last_name>Bloggs<\/last_name>/,
  );
  await expect(page.locator("#content")).toHaveText(
    /<email>test@example.com<\/email>/,
  );
  await expect(page.locator("#content")).toHaveText(
    /<reason>suggestion<\/reason>/,
  );
  await expect(page.locator("#content")).toHaveText(/<enquiry>Good<\/enquiry>/);
});
