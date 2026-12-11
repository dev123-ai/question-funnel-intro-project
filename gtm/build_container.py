import json, datetime
MID = "G-C1BM5DK5QD"
A, C = "0", "0"
def p(k, v, t="TEMPLATE"): return {"type": t, "key": k, "value": v}
def base(kind, i, name): return {"accountId": A, "containerId": C, f"{kind}Id": str(i), "name": name}
def ga4_event(i, name, event, trig, params):
    t = base("tag", i, name)
    t.update({"type": "gaawe", "tagFiringOption": "ONCE_PER_EVENT", "firingTriggerId": [trig],
      "parameter": [p("sendEcommerceData", "false", "BOOLEAN"), p("eventName", event), p("measurementIdOverride", MID),
        {"type": "LIST", "key": "eventSettingsTable", "list": [
          {"type": "MAP", "map": [p("parameter", k), p("parameterValue", v)]} for k, v in params]}]})
    return t
def html_tag(i, name, path, trig):
    t = base("tag", i, name)
    t.update({"type": "html", "tagFiringOption": "ONCE_PER_EVENT", "firingTriggerId": [trig],
      "parameter": [p("html", open(path).read()), p("supportDocumentWrite", "false", "BOOLEAN")]})
    return t
def click_trigger(i, name, selector):
    t = base("trigger", i, name)
    t.update({"type": "CLICK", "filter": [{"type": "CSS_SELECTOR", "parameter": [p("arg0", "{{Click Element}}"), p("arg1", selector)]}]})
    return t
triggers = [
  click_trigger(101, "Click - Buy button", "#buy-btn, #buy-btn *"),
  click_trigger(102, "Click - Sign Up button", "#signup-btn, #signup-btn *"),
  dict(base("trigger", 103, "CE - signup_submit (form submitted)"), type="CUSTOM_EVENT",
       customEventFilter=[{"type": "EQUALS", "parameter": [p("arg0", "{{_event}}"), p("arg1", "signup_submit")]}]),
  dict(base("trigger", 104, "DOM Ready - All pages"), type="DOM_READY"),
]
tags = [
  ga4_event(201, "GA4 Event - buy_click", "buy_click", "101", [("link_url", "{{Click URL}}"), ("button_text", "{{Click Text}}")]),
  ga4_event(202, "GA4 Event - signup_click", "signup_click", "102", [("button_text", "{{Click Text}}")]),
  ga4_event(203, "GA4 Event - generate_lead (sign-up submitted)", "generate_lead", "103", [("form_name", "{{DLV - form_name}}"), ("method", "elementor_popup_form")]),
  html_tag(204, "cHTML - Elementor form listener + GA client id field", "elementor-form-listener.html", "104"),
  html_tag(205, "cHTML - Pass GA4 ids to Shopify Buy link", "buy-link-decorator.html", "104"),
]
variables = [dict(base("variable", 301, "DLV - form_name"), type="v",
  parameter=[p("dataLayerVersion", "2", "INTEGER"), p("setDefaultValue", "false", "BOOLEAN"), p("name", "form_name")])]
builtins = [{"accountId": A, "containerId": C, "type": t, "name": n} for t, n in
  [("CLICK_ELEMENT","Click Element"),("CLICK_ID","Click ID"),("CLICK_URL","Click URL"),("CLICK_TEXT","Click Text"),("CLICK_CLASSES","Click Classes"),("EVENT","Event"),("PAGE_URL","Page URL"),("PAGE_PATH","Page Path")]]
out = {"exportFormatVersion": 2, "exportTime": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
  "containerVersion": {"accountId": A, "containerId": C, "containerVersionId": "0",
    "container": {"accountId": A, "containerId": C, "name": "Landing page + Shopify store", "publicId": "GTM-WCG43P45", "usageContext": ["WEB"]},
    "tag": tags, "trigger": triggers, "variable": variables, "builtInVariable": builtins}}
json.dump(out, open("gtm-container-GTM-WCG43P45.json", "w"), indent=2)
print("tags", len(tags), "triggers", len(triggers))
