Guia de Configuração do Ambiente Virtual (.venv)

Siga o passo a passo abaixo no terminal do seu VS Code para isolar o ambiente e instalar as dependências necessárias do projeto.

Passo 1: Abrir o terminal no VS Code

Abra a pasta do seu projeto no VS Code e abra o terminal integrado (Ctrl + Shift + ' ou vá em Terminal > New Terminal).

Passo 2: Criar o Ambiente Virtual (Se ainda não tiver criado)

Se a pasta .venv ainda não aparecer no seu projeto, crie-a com o comando abaixo:

python -m venv .venv


Passo 3: Ativar o Ambiente Virtual

Dependendo do seu sistema operacional e do terminal que está usando no VS Code, execute o comando correspondente:

No Windows (PowerShell - Padrão do VS Code):

.venv\Scripts\Activate.ps1


Nota para o Windows: Se você receber um erro de "Script de Execução Desabilitado", rode o comando abaixo primeiro no PowerShell e depois tente ativar novamente:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

No Windows (Prompt de Comando - CMD):

.venv\Scripts\activate.bat


No Linux / macOS (Bash/Zsh):

source .venv/bin/activate


Como saber se deu certo? O início da sua linha de comando no terminal deve mudar e exibir o indicador do ambiente virtual ativo, assim: (.venv) PS C:\Users\...> ou (.venv) user@machine:~$.

Passo 4: Atualizar o Gerenciador de Pacotes (Pip)

Sempre atualize o pip antes de instalar pacotes novos para evitar falhas de compilação:

python -m pip install --upgrade pip


Passo 5: Instalar as Bibliotecas

Com o ambiente ativo, instale todas as dependências mapeadas no arquivo requirements.txt:

pip install -r requirements.txt


Passo 6: Executar o Projeto!

Agora que as dependências estão no ambiente virtual isolado, você pode rodar os arquivos do projeto tranquilamente:

Rodar a migração do banco:

python src/db_setup.py


Subir o Dashboard:

streamlit run app.py