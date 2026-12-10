select
    order_date,
    count(*) as orders,
    round(sum(amount_gbp), 2) as revenue_gbp
from {{ ref('stg_orders') }}
group by order_date
