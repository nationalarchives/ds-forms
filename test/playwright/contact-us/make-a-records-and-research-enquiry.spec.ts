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
  emailTooLong: /Email must be 1,000 characters or fewer/,
  emptyEmail: /Enter your email address/,
  invalidEmail:
    /Enter an email address in the correct format, like name@example.com/,
  invalidCountry: /Select a country/,
  emptyEnquiry: /Enter details of your enquiry/,
  enquiryTooLong: /Enquiry must be 1,000 characters or fewer/,
  altchaNotVerified: /Check the box to confirm that you are human/,
};

test("validate HTML and check accessibility", async ({ page }) => {
  await page.goto("/contact-us/make-a-records-and-research-enquiry/");
  // Ignore invalid IDs because ALTCHA inserts a style block with the invalid ID "__altcha-css"
  await validateHtml(page /*, { "valid-id": ["error", { relaxed: true }] }*/);
  await checkAccessibility(page);
});

test("empty data", async ({ page }) => {
  await page.goto("/contact-us/make-a-records-and-research-enquiry/");

  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator("main")).toHaveText(/There is a problem/);
  await expect(page.locator("main")).toHaveText(errors.emptyFirstName);
  await expect(page.locator("main")).toHaveText(errors.emptyLastName);
  await expect(page.locator("main")).toHaveText(errors.emptyEmail);
  await expect(page.locator("main")).toHaveText(errors.emptyEnquiry);
  // await expect(page.locator("main")).toHaveText(errors.altchaNotVerified);
  await checkAccessibility(page);

  await page.goto("/contact-us/make-a-records-and-research-enquiry/complete/");
  await expect(page).toHaveURL(
    /\/contact-us\/make-a-records-and-research-enquiry\//,
  );
});

test("invalid data", async ({ page }) => {
  await page.goto("/contact-us/make-a-records-and-research-enquiry/");

  const name = longString(1001);
  await page.getByLabel("Title").fill(name);
  await page.getByLabel("First name").fill(name);
  await page.getByLabel("Last name").fill(name);
  await page.getByLabel("Email").fill(longString(1001));
  await page.getByLabel("Enquiry").fill(longString(1001));
  await page.getByRole("button", { name: "Submit" }).click();

  await expect(page.locator("main")).toHaveText(/There is a problem/);
  await expect(page.locator("main")).toHaveText(errors.titleTooLong);
  await expect(page.locator("main")).toHaveText(errors.firstNameTooLong);
  await expect(page.locator("main")).toHaveText(errors.lastNameTooLong);
  await expect(page.locator("main")).toHaveText(errors.emailTooLong);
  await expect(page.locator("main")).toHaveText(errors.enquiryTooLong);

  await page.getByLabel("Email").fill("foobar");
  await page.getByLabel("Country (optional)").evaluate((el, newOption) => {
    el.innerHTML += newOption;
  }, `<option value="foobar">foobar</option>`);
  await page.getByLabel("Country (optional)").selectOption("foobar");
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator("main")).toHaveText(errors.invalidEmail);
  await expect(page.locator("main")).toHaveText(errors.invalidCountry);
});

test("complete", async ({ page }) => {
  await page.goto("/contact-us/make-a-records-and-research-enquiry/");

  await page.getByLabel("Title").fill("Mr");
  await page.getByLabel("First name").fill("Joe");
  await page.getByLabel("Last name").fill("Bloggs");
  await page.getByLabel("Email").fill("test@example.com");
  await page.getByLabel("Country (optional)").selectOption("GB");
  await page.getByLabel("Enquiry").fill("Help me");
  await page.getByRole("button", { name: "Submit" }).click();
  await validateHtml(page /*, { "valid-id": ["error", { relaxed: true }] }*/);
  await checkAccessibility(page);
  await expect(page.locator("main")).toHaveText(/Enquiry submitted/);

  await page.goto("http://localhost:65512");
  await page.waitForTimeout(1000);
  await expect(page.locator("#content")).toHaveText(
    /Subject: \? FOI DIRECT GENAA/,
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
    /<contact_email>test@example.com<\/contact_email>/,
  );
  await expect(page.locator("#content")).toHaveText(
    /<enquiry>Help me<\/enquiry>/,
  );
  await expect(page.locator("#content")).toHaveText(
    /<contact_country>GB<\/contact_country>/,
  );
});
