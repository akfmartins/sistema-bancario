from datetime import datetime

def depositar(saldo, valor, extrato, /):
    if valor > 0:
        saldo += valor
        extrato.append(f"Depósito: R$ {valor:.2f}")
    else:
        print("Operação falhou! O valor informado é inválido.")
    return saldo, extrato


def sacar(*, saldo, valor, extrato, limite, numero_saques, limite_saques):
    if valor > saldo:
        print("Operação falhou! Você não tem saldo suficiente.")
    elif valor > limite:
        print("Operação falhou! O valor do saque excede o limite.")
    elif numero_saques >= limite_saques:
        print("Operação falhou! Número máximo de saques excedido.")
    elif valor > 0:
        saldo -= valor
        extrato.append(f"Saque: R$ {valor:.2f}")
        numero_saques += 1
    else:
        print("Operação falhou! O valor informado é inválido.")
    return saldo, extrato, numero_saques


def mostrar_extrato(saldo, /, *, extrato):
    print("\n================ EXTRATO ================")
    print("Não foram realizadas movimentações." if not extrato else "\n".join(extrato))
    print(f"\nSaldo: R$ {saldo:.2f}")
    print("==========================================")


def criar_usuario(usuarios):
    cpf = input("Informe o CPF (somente números): ")
    usuario = filtrar_usuario(cpf, usuarios)

    if usuario:
        print("Já existe usuário com esse CPF!")
        return

    nome = input("Informe o nome completo: ")
    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ")
    endereco = input("Informe o endereço (logradouro, nº - bairro - cidade/UF): ")

    usuarios.append({"nome": nome, "data_nascimento": data_nascimento, "cpf": cpf, "endereco": endereco})
    print("Usuário criado com sucesso!")


def filtrar_usuario(cpf, usuarios):
    usuarios_filtrados = [usuario for usuario in usuarios if usuario["cpf"] == cpf]
    return usuarios_filtrados[0] if usuarios_filtrados else None


def criar_conta(agencia, numero_conta, usuarios, contas):
    cpf = input("Informe o CPF do usuário: ")
    usuario = filtrar_usuario(cpf, usuarios)

    if usuario:
        contas.append({
            "agencia": agencia,
            "numero_conta": numero_conta,
            "usuario": usuario,
            "saldo": 0,
            "extrato": [],
            "chaves_pix": [],
            "numero_saques": 0
        })
        print("Conta criada com sucesso!")
        return contas
    else:
        print("Usuário não encontrado, criação de conta encerrada.")


def listar_contas(contas):
    for conta in contas:
        linha = f"""\
Agência: {conta['agencia']}
C/C: {conta['numero_conta']}
Titular: {conta['usuario']['nome']}
Saldo: R$ {conta['saldo']:.2f}
Chaves Pix: {', '.join(conta['chaves_pix']) if conta['chaves_pix'] else 'Nenhuma cadastrada'}
"""
        print(linha)


def cadastrar_chave_pix(conta, contas):
    chave = input("Informe a chave Pix (CPF, e-mail, telefone ou aleatória): ")

    # Verifica se já existe em outra conta
    for c in contas:
        if chave in c["chaves_pix"]:
            print("Essa chave Pix já está cadastrada em outra conta.")
            return

    conta["chaves_pix"].append(chave)
    print("Chave Pix cadastrada com sucesso!")


def transferir_pix_por_chave(contas, cpf_origem, chave_destino, valor):
    conta_origem = next((c for c in contas if c["usuario"]["cpf"] == cpf_origem), None)
    conta_destino = next((c for c in contas if chave_destino in c["chaves_pix"]), None)

    if not conta_origem:
        print("Conta de origem não encontrada.")
        return contas

    if not conta_destino:
        print("Conta de destino não encontrada para essa chave Pix.")
        return contas

    if valor <= 0:
        print("Valor inválido para transferência.")
        return contas

    if conta_origem["saldo"] < valor:
        print("Saldo insuficiente para transferência.")
        return contas

    # Realiza a transferência
    conta_origem["saldo"] -= valor
    conta_origem["extrato"].append(f"Pix enviado: R$ {valor:.2f} para chave {chave_destino}")

    conta_destino["saldo"] += valor
    conta_destino["extrato"].append(f"Pix recebido: R$ {valor:.2f} de CPF {cpf_origem}")

    # Gera comprovante
    comprovante = f"""
================ COMPROVANTE PIX ================
Data/Hora: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
Origem: Agência {conta_origem['agencia']} Conta {conta_origem['numero_conta']} - {conta_origem['usuario']['nome']}
Destino: Agência {conta_destino['agencia']} Conta {conta_destino['numero_conta']} - {conta_destino['usuario']['nome']}
Chave Pix destino: {chave_destino}
Valor: R$ {valor:.2f}
===============================================
"""
    print(comprovante)
    return contas


# ============================
# PROGRAMA PRINCIPAL
# ============================

def main():
    LIMITE_SAQUES = 3
    AGENCIA = "0001"

    usuarios = []
    contas = []

    while True:
        opcao = input("""
1 - Depositar
2 - Sacar
3 - Extrato
4 - Novo Usuário
5 - Nova Conta
6 - Listar Contas
7 - Cadastrar chave Pix
8 - Transferência via chave Pix
0 - Sair

=> """)

        if opcao == "1":
            cpf = input("Informe o CPF da conta: ")
            conta = next((c for c in contas if c["usuario"]["cpf"] == cpf), None)
            if conta:
                valor = float(input("Informe o valor do depósito: "))
                conta["saldo"], conta["extrato"] = depositar(conta["saldo"], valor, conta["extrato"])
            else:
                print("Conta não encontrada.")

        elif opcao == "2":
            cpf = input("Informe o CPF da conta: ")
            conta = next((c for c in contas if c["usuario"]["cpf"] == cpf), None)
            if conta:
                valor = float(input("Informe o valor do saque: "))
                conta["saldo"], conta["extrato"], conta["numero_saques"] = sacar(
                    saldo=conta["saldo"],
                    valor=valor,
                    extrato=conta["extrato"],
                    limite=500,
                    numero_saques=conta["numero_saques"],
                    limite_saques=LIMITE_SAQUES,
                )
            else:
                print("Conta não encontrada.")

        elif opcao == "3":
            cpf = input("Informe o CPF da conta: ")
            conta = next((c for c in contas if c["usuario"]["cpf"] == cpf), None)
            if conta:
                mostrar_extrato(conta["saldo"], extrato=conta["extrato"])
            else:
                print("Conta não encontrada.")

        elif opcao == "4":
            criar_usuario(usuarios)

        elif opcao == "5":
            numero_conta = len(contas) + 1
            criar_conta(AGENCIA, numero_conta, usuarios, contas)

        elif opcao == "6":
            listar_contas(contas)

        elif opcao == "7":
            cpf = input("Informe o CPF da conta: ")
            conta = next((c for c in contas if c["usuario"]["cpf"] == cpf), None)
            if conta:
                cadastrar_chave_pix(conta, contas)
            else:
                print("Conta não encontrada.")

        elif opcao == "8":
            cpf_origem = input("Informe o CPF da conta de origem: ")
            chave_destino = input("Informe a chave Pix de destino: ")
            valor = float(input("Informe o valor da transferência: "))
            contas = transferir_pix_por_chave(contas, cpf_origem, chave_destino, valor)

        elif opcao == "0":
            break

        else:
            print("Operação inválida, por favor selecione novamente a operação desejada.")


main()
