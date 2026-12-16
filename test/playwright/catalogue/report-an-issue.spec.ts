import { test, expect } from "../fixtures";
import validateHtml from "../lib/validate-html.ts";
import { longString } from "../lib/utils.ts";
import checkAccessibility from "../lib/check-accessibility.ts";

const errors = {
  emptyIaid: /Enter the record IAID/,
  invalidIaid: /Enter a valid record IAID/,
  iaidTooLong: /Record IAID must be 100 characters or fewer/,
  emptyDescription: /Enter a description of the error/,
  descriptionTooLong: /Error description must be 1,000 characters or fewer/,
  emptyCorrectInformation: /Enter the correct information/,
  correctInformationTooLong:
    /Correct information must be 1,000 characters or fewer/,
  additionalInformationTooLong:
    /Additional information must be 1,000 characters or fewer/,
  invalidEmail:
    /Enter an email address in the correct format, like name@example.com/,
  emailTooLong: /Email must be 1,000 characters or fewer/,
};

const recordIaid = "C1234";

test("validate HTML and check accessibility", async ({ page }) => {
  await page.goto("/catalogue/report-an-issue/");
  await validateHtml(page);
  await checkAccessibility(page);
});

test("filled in too quickly", async ({ page }) => {
  await page.goto("/catalogue/report-an-issue/");
  await expect(page.locator("main")).not.toHaveText(/Too many requests/);
  await page.waitForTimeout(3500);
  await page.getByRole("button", { name: "Submit issue" }).click();
  await expect(page.locator("main")).not.toHaveText(/Too many requests/);

  await page.goto("/catalogue/report-an-issue/");
  await expect(page.locator("main")).not.toHaveText(/Too many requests/);
  await page.waitForTimeout(100);
  await page.getByRole("button", { name: "Submit issue" }).click();
  await expect(page.locator("main")).toHaveText(/Too many requests/);
});

test("empty data", async ({ page }) => {
  await page.goto("/catalogue/report-an-issue/");

  await page.waitForTimeout(3500);
  await page.getByRole("button", { name: "Submit issue" }).click();
  await expect(page.locator("main")).toHaveText(/There is a problem/);
  await expect(page.locator("main")).toHaveText(errors.emptyIaid);
  await expect(page.locator("main")).toHaveText(errors.emptyDescription);
  await expect(page.locator("main")).toHaveText(errors.emptyCorrectInformation);
  await expect(page.locator("main")).not.toHaveText(errors.invalidEmail);

  await page.goto("/catalogue/report-an-issue/complete/");
  await expect(page).toHaveURL(/\/catalogue\/report-an-issue\//);
});

test("invalid data", async ({ page }) => {
  await page.goto("/catalogue/report-an-issue/");

  await page.waitForTimeout(3500);
  await page.getByLabel("Record IAID").fill("invalid");
  await page.getByLabel("What is the error?").fill(longString(1001));
  await page
    .getByLabel("What is the correct information?")
    .fill(longString(1001));
  await page
    .getByLabel("Any additional information? (optional)")
    .fill(longString(1001));
  await page.getByLabel("Email address").fill("invalid");
  await page.getByRole("button", { name: "Submit issue" }).click();
  await expect(page.locator("main")).toHaveText(/There is a problem/);
  await expect(page.locator("main")).toHaveText(errors.invalidIaid);
  await expect(page.locator("main")).toHaveText(errors.descriptionTooLong);
  await expect(page.locator("main")).toHaveText(
    errors.correctInformationTooLong,
  );
  await expect(page.locator("main")).toHaveText(
    errors.additionalInformationTooLong,
  );
  await expect(page.locator("main")).toHaveText(errors.invalidEmail);

  await page.waitForTimeout(3500);
  await page.getByLabel("Record IAID").fill(longString(101));
  await page.getByLabel("Email address").fill(longString(1001));
  await page.getByRole("button", { name: "Submit issue" }).click();
  await expect(page.locator("main")).toHaveText(errors.iaidTooLong);
  await expect(page.locator("main")).toHaveText(errors.emailTooLong);
});

test("user input cannot inject executable markup", async ({ page }) => {
  const payload = `"><img src=x onerror="document.body.dataset.xssExecuted='true'">`;

  await page.goto("/catalogue/report-an-issue/");
  await page.waitForTimeout(3500);
  await page.getByLabel("Record IAID").fill("invalid");
  await page
    .getByLabel("What is the error?")
    .fill("A description of the issue");
  await page
    .getByLabel("What is the correct information?")
    .fill("The expected information");
  await page.getByLabel("Full name (optional)").fill(payload);
  await page.getByRole("button", { name: "Submit issue" }).click();

  await expect(page.locator("main")).toHaveText(errors.invalidIaid);
  await expect(page.locator("main img[onerror]")).toHaveCount(0);
  await expect(page.locator("body")).not.toHaveAttribute(
    "data-xss-executed",
    "true",
  );
  await expect(page.getByLabel("Full name (optional)")).toHaveValue(payload);
});

test("prefilled IAID", async ({ page }) => {
  await page.goto(`/catalogue/report-an-issue/?iaid=${recordIaid}`);

  await expect(page.locator("main")).toHaveText(/Selected record/);
  await expect(page.locator("main")).toContainText(recordIaid);
  await expect(page.locator("main")).toHaveText(/Reference number/);
  await expect(page.locator("main")).toHaveText(/BA/);
});

test("complete", async ({ page }) => {
  await page.goto("/catalogue/report-an-issue/");

  await page.waitForTimeout(3500);
  await page.getByLabel("Record IAID").fill(recordIaid);
  await page.getByLabel("What is the error?").fill("Something");
  await page.getByLabel("What is the correct information?").fill("Nothing");
  await page.getByRole("button", { name: "Submit issue" }).click();
  await expect(page).toHaveURL(/\/catalogue\/report-an-issue\/complete\//);
  await expect(page.locator("main")).toHaveText(/Issue submitted/);
  await expect(page.locator("main")).toHaveText(
    /Thank you for taking the time to help us improve the catalogue\. We may contact you within the next 10 days if we need further information\./,
  );
  await expect(page.locator("main")).toHaveText(
    /We will not be able to notify you if your suggestion is successful\. This is due to the high volume of suggestions we receive\./,
  );
  await validateHtml(page);
  await checkAccessibility(page);

  await page.waitForTimeout(3500);
  await page.getByRole("link", { name: "Submit another issue" }).click();
  await expect(page).toHaveURL(/\/catalogue\/report-an-issue\//);

  await page.waitForTimeout(3500);
  await page.goto("/catalogue/report-an-issue/complete/");
  await expect(page).toHaveURL(/\/catalogue\/report-an-issue\//);
});
