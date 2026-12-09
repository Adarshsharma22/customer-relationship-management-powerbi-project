# CRM Database Entity-Relationship (ER) Diagram

This document defines the relational structure of `crm_database` across its 6 core tables.

## Mermaid ER Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : "places"
    CUSTOMERS ||--o{ CUSTOMER_INTERACTIONS : "initiates"
    ORDERS ||--|{ ORDER_ITEMS : "contains"
    PRODUCTS ||--o{ ORDER_ITEMS : "included_in"
    ORDERS ||--o{ PAYMENTS : "settled_by"

    CUSTOMERS {
        integer customer_id PK
        varchar first_name
        varchar last_name
        varchar gender
        smallint age
        varchar email UK
        varchar phone
        varchar state
        varchar city
        char pincode
        date registration_date
        varchar customer_segment
    }

    PRODUCTS {
        integer product_id PK
        varchar product_name
        varchar category
        numeric price
    }

    ORDERS {
        integer order_id PK
        integer customer_id FK
        date order_date
        varchar order_status
        varchar payment_method
        numeric total_amount
    }

    ORDER_ITEMS {
        integer order_item_id PK
        integer order_id FK
        integer product_id FK
        integer quantity
        numeric unit_price
    }

    PAYMENTS {
        integer payment_id PK
        integer order_id FK
        date payment_date
        varchar payment_method
        varchar payment_status
        numeric amount
    }

    CUSTOMER_INTERACTIONS {
        integer interaction_id PK
        integer customer_id FK
        date interaction_date
        varchar interaction_type
        varchar interaction_channel
        text remarks
    }
```

## Relationship Summary

| Parent Table | Child Table | Cardinality | Foreign Key | Delete Behavior |
| :--- | :--- | :---: | :--- | :--- |
| `customers` | `orders` | `1 : N` | `orders.customer_id` | `ON DELETE RESTRICT` |
| `customers` | `customer_interactions` | `1 : N` | `customer_interactions.customer_id` | `ON DELETE CASCADE` |
| `orders` | `order_items` | `1 : N` | `order_items.order_id` | `ON DELETE CASCADE` |
| `products` | `order_items` | `1 : N` | `order_items.product_id` | `ON DELETE RESTRICT` |
| `orders` | `payments` | `1 : N` | `payments.order_id` | `ON DELETE CASCADE` |
