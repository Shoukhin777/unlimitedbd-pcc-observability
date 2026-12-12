# UnlimitedBD PCC Observability

Created and owned by Shoukhin.

Collect selected WAN interface counters from RouterOS and compare measured per-lane throughput and normalized share over an observation window.

## Quick start

Python 3.10 or newer; standard library only. Use a dedicated trusted local workspace. No installation into a live service is required.

The example compares synthetic before/after counters. To collect a read-only observation, use --collect APPROVED_HTTPS_ROOT with a JSON mapping array containing id and interface fields. Two observations can be compared after converting to the example format. Credentials are read from ROUTEROS_USER and ROUTEROS_PASSWORD.

```sh
python tool.py example.json
```

## Tests

```sh
python -m unittest -v
```

## AI and automation integration

Input: Explicit logical lane labels mapped to authorized interface names, before/after byte counters and expected relative weights.

Output: Per-lane receive/transmit Mbps, traffic share, expected share and reset evidence.

Limitations: Measures interface counters, not individual connections or proof of PCC correctness. Unrelated traffic can affect shares. No speed tests, route changes or live router queries during verification.

Use only authorized data and systems. Do not publish local inventories, credentials or configuration. This is a scoped v0.1 community implementation, not a certification of the original private deployment.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#Pcc #Multiwan #Routeros #Observability #Throughput #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.
