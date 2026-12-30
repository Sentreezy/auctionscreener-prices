# auctionscreener-prices

A daily index of TCGplayer's public Pokemon card prices (English and Japanese), taken from
[TCGCSV](https://tcgcsv.com), which publishes them for programs to read. It is rebuilt once a day by a
GitHub Actions workflow and published as `prices.json.gz` on the `latest` release, so AuctionScreener
can download one small file instead of hundreds of requests. No keys, accounts or personal data.
