# Poshuk — find your family

**[Українською](README.md)**

Poshuk ("search" in Ukrainian) is an [MCP](https://modelcontextprotocol.io) server that helps an AI assistant research a family history carefully: where the records are, how a name may be spelled, and whether a record is really about your person.

- **198 archives and databases in 61 countries**, each with what it holds and how to search it.
- **Program or person:** every source has a mode (`api`, `ask`, `link`, `manual`, `request`), so the assistant does not query sites that forbid it. Terms were read for some of the sites only; the rest are `link`.
- **Strict evidence:** a name, a patronymic and a year are only "probable". "Confirmed" needs a strong fact: mother, spouse, children, exact place or exact date.
- **Tree checks:** a child born after the divorce, duplicates, impossible dates.
- **Ukrainian spellings:** Бєляєв, Беляев, Бѣляевъ and Beliaev are one surname.

```sh
claude mcp add poshuk -- uvx --from git+https://github.com/OlexaStudio/Poshuk poshuk
```

See the [reference](docs/reference.md) for all tools and other assistants.

Poshuk is based on [genealogy-mcp](https://github.com/igormel81/genealogy-mcp) by Igor Melnikov; the changes are in the [changelog](CHANGELOG.md). [MIT license](LICENSE).
