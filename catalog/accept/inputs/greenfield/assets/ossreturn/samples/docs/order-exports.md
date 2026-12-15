# Order exports (shop and marketplaces, one CSV per quarter)

order_id,order_date,channel,ship_to_country,currency,line,sku,category,gross_amount
- channel: shop (our web shop), trailmart, alpendeal (marketplaces; we are the seller of record, they collect the
  money and pay out);
- gross_amount: what the customer paid for the line, VAT included, in the order currency; shipping is a line with
  sku SHIP and category shipping.
Refunds (refunds/*.csv): refund_id,refund_date,order_id,line,gross_refunded.
