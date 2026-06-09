import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# CONFIGURAÇÃO DA PÁGINA
# ==========================

st.set_page_config(
    page_title="Dashboard Olist",
    layout="wide"
)

st.title(" Dashboard E-commerce Olist")

st.write(
    "Análise de comportamento de clientes e pedidos"
)

# ==========================
# CARREGAMENTO DOS DADOS
# ==========================

@st.cache_data
def carregar_dados():

    customers = pd.read_csv(
        "olist_customers_dataset.csv"
    )

    orders = pd.read_csv(
        "olist_orders_dataset.csv"
    )

    payments = pd.read_csv(
        "olist_order_payments_dataset.csv"
    )

    reviews = pd.read_csv(
        "olist_order_reviews_dataset.csv"
    )

    products = pd.read_csv(
        "olist_products_dataset.csv"
    )

    items = pd.read_csv(
        "olist_order_items_dataset.csv"
    )

    return (
        customers,
        orders,
        payments,
        reviews,
        products,
        items
    )


(
    customers,
    orders,
    payments,
    reviews,
    products,
    items
) = carregar_dados()

# ==========================
# PREPARAÇÃO DOS DADOS
# ==========================

df = orders.merge(
    customers,
    on="customer_id"
)

df_items = items.merge(
    products,
    on="product_id"
)

# Datas
orders[
    "order_purchase_timestamp"
] = pd.to_datetime(
    orders[
        "order_purchase_timestamp"
    ]
)

orders[
    "order_delivered_customer_date"
] = pd.to_datetime(
    orders[
        "order_delivered_customer_date"
    ]
)

orders[
    "order_estimated_delivery_date"
] = pd.to_datetime(
    orders[
        "order_estimated_delivery_date"
    ]
)

# Coluna atraso
orders["atrasou"] = (
    orders[
        "order_delivered_customer_date"
    ]
    >
    orders[
        "order_estimated_delivery_date"
    ]
)

# Criar coluna mês
orders["mes"] = (
    orders[
        "order_purchase_timestamp"
    ]
    .dt.to_period("M")
    .astype(str)
)

# ==========================
# FILTRO POR ESTADO
# ==========================

st.sidebar.header("Filtros")

estados = sorted(
    df["customer_state"]
    .unique()
)

estado_selecionado = st.sidebar.selectbox(
    "Estado",
    ["Todos"] + estados
)

if estado_selecionado != "Todos":

    customer_ids = customers[
        customers["customer_state"]
        == estado_selecionado
    ]["customer_id"]

    orders_filtrado = orders[
        orders["customer_id"]
        .isin(customer_ids)
    ]

    df_filtrado = df[
        df["customer_state"]
        == estado_selecionado
    ]

else:
    orders_filtrado = orders
    df_filtrado = df

# ==========================
# KPIs
# ==========================

ticket_medio = payments[
    "payment_value"
].mean()

total_pedidos = orders_filtrado[
    "order_id"
].nunique()

review_media = reviews[
    "review_score"
].mean()

percentual_atraso = (
    orders_filtrado[
        "atrasou"
    ].mean()
) * 100

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    " Total de Pedidos",
    f"{total_pedidos:,}"
)

col2.metric(
    " Ticket Médio",
    f"R$ {ticket_medio:.2f}"
)

col3.metric(
    " Review Média",
    f"{review_media:.2f}"
)

col4.metric(
    " Pedidos Atrasados",
    f"{percentual_atraso:.1f}%"
)

st.divider()

# ==========================
# GRÁFICOS
# ==========================

col1, col2 = st.columns(2)

# Top estados
with col1:

    st.subheader(
        "Top Estados"
    )

    fig, ax = plt.subplots()

    (
        df_filtrado[
            "customer_state"
        ]
        .value_counts()
        .head(10)
        .plot(
            kind="bar",
            ax=ax
        )
    )

    plt.xticks(rotation=45)

    st.pyplot(fig)

# Reviews
with col2:

    st.subheader(
        "Distribuição das Reviews"
    )

    fig, ax = plt.subplots()

    (
        reviews[
            "review_score"
        ]
        .value_counts()
        .sort_index()
        .plot(
            kind="bar",
            ax=ax
        )
    )

    st.pyplot(fig)

st.divider()

# ==========================
# TOP CATEGORIAS
# ==========================

st.subheader(
    "Top Categorias"
)

fig, ax = plt.subplots(
    figsize=(10, 4)
)

(
    df_items[
        "product_category_name"
    ]
    .value_counts()
    .head(10)
    .plot(
        kind="bar",
        ax=ax
    )
)

plt.xticks(rotation=45)

st.pyplot(fig)

st.divider()

# ==========================
# EVOLUÇÃO DAS VENDAS
# ==========================

st.subheader(
    "Pedidos ao longo do tempo"
)

pedidos_mes = (
    orders_filtrado
    .groupby("mes")
    .size()
)

fig, ax = plt.subplots(
    figsize=(12, 4)
)

pedidos_mes.plot(ax=ax)

plt.xticks(rotation=45)

st.pyplot(fig)

st.divider()

# ==========================
# INSIGHTS
# ==========================

st.subheader(
    " Principais Insights"
)

st.markdown(
    """
- São Paulo concentra grande volume de pedidos.

- A maioria das avaliações é positiva.

- Pedidos atrasados tendem a impactar a experiência do cliente.

- Algumas categorias concentram grande parte das vendas.

- Existe sazonalidade nas compras ao longo do tempo.
"""
)