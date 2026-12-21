<#
.SYNOPSIS
  Prepara a pasta data/ do relatório a partir das bases originais em Excel.

.DESCRIPTION
  Clientes e Lojas trazem dados pessoais (nome, e-mail, documento, gerente).
  O repositório é público, então essas colunas são descartadas aqui, antes de
  qualquer arquivo entrar no git: o relatório não usa nenhuma delas.
  As demais bases não têm dado pessoal e são copiadas sem alteração.

  Requer o Microsoft Excel instalado (leitura via COM).

.EXAMPLE
  .\scripts\anonimizar-bases.ps1 -Origem "D:\Estudos\PROJETOS POWER BI"
#>
param(
    [string]$Origem,
    [string]$Destino
)

$ErrorActionPreference = 'Stop'

# $PSScriptRoot fica vazio no param() do PowerShell 5.1; por isso os padrões são resolvidos aqui.
$raizRepo = Split-Path -Parent $PSScriptRoot
if (-not $Origem)  { $Origem  = Split-Path -Parent $raizRepo }
if (-not $Destino) { $Destino = Join-Path $raizRepo 'data' }

$ARQUIVOS_SEM_DADO_PESSOAL = @(
    'Base Vendas - 2020.xlsx',
    'Base Vendas - 2021.xlsx',
    'Base Vendas - 2022.xlsx',
    'Base Devoluções.xlsx',
    'Cadastro Produtos.xlsx',
    'Cadastro Localidades.xlsx',
    'Imagens.xlsx'
)
$CABECALHO_ID_CLIENTE = 'ID Cliente'
$CULTURA_DATA_ORIGEM = [Globalization.CultureInfo]::GetCultureInfo('en-US')   # nascimento vem como texto m/d/aaaa

function Get-ValoresPlanilha([object]$excel, [string]$caminho) {
    $pasta = $excel.Workbooks.Open($caminho, 0, $true)
    try { return , $pasta.Worksheets.Item(1).UsedRange.Value2 }
    finally { $pasta.Close($false) }
}

function Find-LinhaCabecalho([object[,]]$valores, [string]$primeiraColuna) {
    for ($linha = 1; $linha -le $valores.GetLength(0); $linha++) {
        if ([string]$valores[$linha, 1] -eq $primeiraColuna) { return $linha }
    }
    throw "Cabeçalho '$primeiraColuna' não encontrado."
}

function Get-IndiceColunas([object[,]]$valores, [int]$linhaCabecalho) {
    $indice = @{}
    for ($col = 1; $col -le $valores.GetLength(1); $col++) {
        $nome = [string]$valores[$linhaCabecalho, $col]
        if ($nome) { $indice[$nome] = $col }
    }
    return $indice
}

function Convert-Clientes([object[,]]$valores) {
    $cab = Find-LinhaCabecalho $valores $CABECALHO_ID_CLIENTE
    $c = Get-IndiceColunas $valores $cab
    for ($i = $cab + 1; $i -le $valores.GetLength(0); $i++) {
        if ($null -eq $valores[$i, $c['ID Cliente']]) { continue }
        $textoNascimento = [string]($valores[$i, $c['Data Nascimento']])
        $nascimento = [datetime]::ParseExact($textoNascimento, 'M/d/yyyy', $CULTURA_DATA_ORIGEM)
        [pscustomobject]([ordered]@{
            'ID Cliente'      = [int64]$valores[$i, $c['ID Cliente']]
            'Genero'          = $valores[$i, $c['Genero']]
            'Data Nascimento' = $nascimento.ToString('yyyy-MM-dd')
            'Estado Civil'    = $valores[$i, $c['Estado Civil']]
            'Num Filhos'      = [int]$valores[$i, $c['Num Filhos']]
            'Nivel Escolar'   = $valores[$i, $c['Nivel Escolar']]
        })
    }
}

function Convert-Lojas([object[,]]$valores) {
    $c = Get-IndiceColunas $valores 1
    for ($i = 2; $i -le $valores.GetLength(0); $i++) {
        if ($null -eq $valores[$i, $c['ID Loja']]) { continue }
        [pscustomobject]([ordered]@{
            'ID Loja'                  = [int64]$valores[$i, $c['ID Loja']]
            'Nome da Loja'             = $valores[$i, $c['Nome da Loja']]
            'Quantidade Colaboradores' = [int]$valores[$i, $c['Quantidade Colaboradores']]
            'Tipo'                     = $valores[$i, $c['Tipo']]
            'ID Localidade'            = [int64]$valores[$i, $c['id Localidade']]
        })
    }
}

New-Item -ItemType Directory -Force $Destino | Out-Null
foreach ($arquivo in $ARQUIVOS_SEM_DADO_PESSOAL) {
    Copy-Item -LiteralPath (Join-Path $Origem $arquivo) -Destination $Destino -Force
}

$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
try {
    $clientes = @(Convert-Clientes (Get-ValoresPlanilha $excel (Join-Path $Origem 'Cadastro Clientes.xlsx')))
    $lojas    = @(Convert-Lojas    (Get-ValoresPlanilha $excel (Join-Path $Origem 'Cadastro Lojas.xlsx')))
}
finally {
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}

# Sem BOM: com BOM, o primeiro cabeçalho chega ao Power Query com um caractere invisível na frente.
function Save-CsvUtf8([object[]]$linhas, [string]$caminho) {
    $texto = $linhas | ConvertTo-Csv -NoTypeInformation
    [IO.File]::WriteAllLines($caminho, [string[]]$texto, (New-Object Text.UTF8Encoding $false))
}
Save-CsvUtf8 $clientes (Join-Path $Destino 'clientes.csv')
Save-CsvUtf8 $lojas    (Join-Path $Destino 'lojas.csv')

Write-Output "clientes.csv: $($clientes.Count) linhas | lojas.csv: $($lojas.Count) linhas | destino: $Destino"
