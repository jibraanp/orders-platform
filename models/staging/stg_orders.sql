with source as (
    select *
    from {{ source('shop', 'raw_orders') }}
),

cleaned as (
    select
        cast(order_id as integer) as order_id,
        cast(customer_id as integer) as customer_id,
        email,
        cast(order_ts as timestamp) as order_ts,
        cast(amount_pence as integer) as amount_pence,
        cast(updated_at as timestamp) as updated_at
    from source
    where email is null
       or not lower(email) like '%@test.com'
),

ranked as (
    select
        *,
        row_number() over (
            partition by order_id
            order by updated_at desc
        ) as version_rank
    from cleaned
)

select
    order_id,
    customer_id,
    email,
    order_ts,
    amount_pence,
    amount_pence / 100.0 as amount_gbp,
    updated_at,
    cast(order_ts as date) as order_date
from ranked
where version_rank = 1
