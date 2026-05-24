import nbformat as nbf

nb = nbf.v4.new_notebook()

# Cells
cells = [
    nbf.v4.new_markdown_cell("# Exploratory Data Analysis (EDA) - Car Price Predictor\nThis notebook contains the EDA for the used car dataset."),
    nbf.v4.new_code_cell("import pandas as pd\nimport numpy as np\nimport matplotlib.pyplot as plt\nimport seaborn as sns\n%matplotlib inline"),
    nbf.v4.new_markdown_cell("## 1. Load Data"),
    nbf.v4.new_code_cell("df = pd.read_csv('car_data.csv')\ndf.head()"),
    nbf.v4.new_code_cell("df.info()"),
    nbf.v4.new_markdown_cell("## 2. Missing Values Analysis"),
    nbf.v4.new_code_cell("df.isnull().sum()"),
    nbf.v4.new_markdown_cell("## 3. Univariate Analysis"),
    nbf.v4.new_code_cell("sns.histplot(df['Price'], bins=30, kde=True)\nplt.title('Distribution of Price')"),
    nbf.v4.new_code_cell("sns.countplot(x='Fuel_Type', data=df)\nplt.title('Fuel Type Distribution')"),
    nbf.v4.new_markdown_cell("## 4. Bivariate Analysis"),
    nbf.v4.new_code_cell("plt.figure(figsize=(10,6))\nsns.boxplot(x='Brand', y='Price', data=df)\nplt.title('Price vs Brand')"),
    nbf.v4.new_code_cell("plt.figure(figsize=(10,6))\nplt.scatter(df['Kilometers_Driven'], df['Price'], alpha=0.5)\nplt.title('Kilometers Driven vs Price')\nplt.xlabel('Kilometers Driven')\nplt.ylabel('Price')"),
    nbf.v4.new_markdown_cell("## 5. Correlation Analysis"),
    nbf.v4.new_code_cell("numeric_cols = df.select_dtypes(include=[np.number]).columns\ncorr = df[numeric_cols].corr()\nplt.figure(figsize=(8,6))\nsns.heatmap(corr, annot=True, cmap='coolwarm')\nplt.title('Correlation Matrix')")
]

nb['cells'] = cells

with open('eda_analysis.ipynb', 'w') as f:
    nbf.write(nb, f)
print("Notebook eda_analysis.ipynb created successfully.")
