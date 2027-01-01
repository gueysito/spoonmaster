# A better answer to "Where should we eat?"

![Spoonmaster: a glowing spoon over a city at night](docs/banner.png)

You know the feeling: a new city, one free night, and a wall of ratings that all say 4.6. Spoonmaster does the digging and gives you a short list you can act on. It is a plugin for [Hermes Agent](https://github.com/NousResearch/hermes-agent).

![Boston seafood picks](docs/screenshots/boston.png)

![Tel Aviv traditional dishes](docs/screenshots/tel-aviv.png)

![Amsterdam rijsttafel picks](docs/screenshots/amsterdam.png)

![Hong Kong roast meat picks](docs/screenshots/hong-kong.png)

![Dubai Mexican picks](docs/screenshots/dubai.png)

## Why you'll love it

- **Real picks, not a wall of results.** Up to three places, each with why it fits and what to order.
- **Finds what locals find.** It reads local critics and reviews in the local language, then answers in yours.
- **58 city guides built in.** Tokyo, Rome, Bangkok, Rio, Tel Aviv, Boston and more. Other cities work too.
- **The practical stuff.** Price, hours and a Google Maps link on every pick. If something isn't confirmed, it says so.
- **It gets to know you.** Save what you love and what you avoid, keep your favorite places, and set up the people you eat with.
- **Nothing to set up.** No extra accounts or keys. Just ask.

## Just ask

- "I'm in Hong Kong for 48 hours and want great roast meats."
- "Steak night in London with a friend, then cocktails nearby."
- "Was that place called ALMA in Lisbon or Porto?"
- "Save the second one for next time."

## How it works

1. **Tell it where you are and what you're craving.** A city or neighborhood is enough.
2. **It does the legwork.** It compares local reviews and critics, then checks the details on official pages when it can.
3. **You get a short list.** Type `/why` to see what else it considered and where the information came from.

## Make it yours (optional)

Answer three quick questions with `/spoon personalize`: what you love, what you avoid, and the kinds of places you like. Tell it how a meal went and it remembers.

## Good to know

- Spoonmaster helps you choose. It doesn't order, pay or book.
- Your saved tastes, places and companion groups (including any dietary needs) stay in a local file on your computer. Pause, export or delete them anytime. What you view can appear in your chat history and reach your AI model provider.
- Searches go through your Hermes web tools, so search and venue sites see the query. If you let Hermes open a page in its browser for a Spoonmaster search, Spoonmaster reads the text printed in that session.
- Confirm allergies and special diets directly with the restaurant.

## Install

```sh
hermes plugins install spoonmaster
```

## More

- [Full guide](docs/guide.md): commands, controls, data handling and development
- [City guides and sources](docs/source-ladders.md)
- [License](LICENSE)
