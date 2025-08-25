import os 
from sys import argv
import shutil

def id_is_unique(file, id: str) -> bool:
    '''
    Verifica se o id é único no arquivo aberto `file` sem utilizar if break

    Args:
        file: arquivo aberto
        id: id a ser verificado
    
    Returns:
        bool: True se o id é único, False caso contrário
    '''
    file.seek(4, os.SEEK_SET)
    record_length_bytes = file.read(2)
    while record_length_bytes:
        record_length = int.from_bytes(record_length_bytes, 'big')
        record = file.read(record_length)
        if record[0:1] != b'*':  # Ignorar registros logicamente removidos
            existing_id = record.decode('utf-8').split('|')[0]
            if existing_id == id:
                return False
        record_length_bytes = file.read(2)
    return True

def to_string_led(file) -> str:
    '''
    Lê o led do arquivo aberto `file` e retorna como string

    Args:
        file: arquivo aberto
    
    Returns:
        str: string representando o led
    '''
    file.seek(0, os.SEEK_SET)
    led_list = []
    offset = int.from_bytes(file.read(4), 'big', signed=True)

    while offset != -1:
        led = []
        led.append(offset)
        file.seek(offset, os.SEEK_SET)
        length = int.from_bytes(file.read(2), 'big')
        led.append(length)
        led_list.append(led)
        file.seek(1, os.SEEK_CUR)  # Pula o byte de remoção
        offset = int.from_bytes(file.read(4), 'big', signed=True)

    len_led = len(led_list)
    resp = 'LED -> '
    for item in led_list:
        resp += f'[offset: {item[0]}, tam:{item[1]}] -> '
    resp += f'fim\nTotal: {len_led} espaços disponíveis.'
    return resp


def search_by_id(file, id: str) -> str:
    '''
    Baseado em uma instância de arquivo aberta apartir de `file` localiza o filme pelo `id`

    Args:
        file: arquivo aberto
        id: id do filme a ser pesquisado
    
    Returns:
        str: linha correspondente ao filme com o id pesquisado
    '''
    file.seek(4, os.SEEK_SET)
    searching_id = ' '

    while searching_id and searching_id != id:
        record_length = file.read(2)
        record = file.read(int.from_bytes(record_length, 'big'))
        if record[0:1] != b'*':
            searching_id = record.decode('utf-8').split('|')[0]
    
    if searching_id != id:
        return (-1, 'Erro: Registro não encontrado!\n')
    return (file.tell() - len(record) - 2, record.decode('utf-8').replace('@', ''))

def switch_led(file, seek_anterior:int, seek_atual:int) -> None:
    '''
    com o `seek_atual` movimenta o ponteiro 3 bytes, lê 4 bytes, e armazena em uma variável.
    Em seguida, move o seek para `seek_anterior`, salta 3 bytes e escreve o valor lido anteriormente.
    Args:
        file: arquivo aberto
        seek_anterior: posição do ponteiro antes de ler o led
        seek_atual: posição do ponteiro após ler o led
    '''
    file.seek(seek_atual + 3, os.SEEK_SET)
    led = file.read(4)
    if seek_anterior == 0:
        file.seek(0, os.SEEK_SET)
    else:
        file.seek(seek_anterior + 3, os.SEEK_SET)
    file.write(led)

def insert_record(file, record: str) -> None:
    '''
    Insere um registro no arquivo aberto `file`

    Args:
        file: arquivo aberto
        record: registro a ser inserido
    '''
    is_unique = id_is_unique(file, record.split('|')[0])
    if not is_unique:
        print(f'Erro: Registro com id {record.split("|")[0]} já existe.\n')
        return
    
    
    file.seek(0, os.SEEK_SET)
    new_record_encoded = record.encode('utf-8')
    new_record_length = len(new_record_encoded)
    print(f'Iserção do registro de chave "{record.split("|")[0]}" ({new_record_length} bytes)')

    seek_anterior = 0
    seek_atual = 0
    record_length = 0

    while record_length < new_record_length:
        seek_anterior = seek_atual
        seek_atual = int.from_bytes(file.read(4), 'big', signed=True)
        if seek_atual == -1:
            # Se o ponteiro for -1, significa que não há mais registros disponíveis
            # Então, vamos inserir o novo registro no final do arquivo
            file.seek(0, os.SEEK_END)
            file.write(new_record_length.to_bytes(2, 'big'))
            file.write(new_record_encoded)
            print('Local: fim do arquivo\n')
            return
        file.seek(seek_atual, os.SEEK_SET)
        record_length = int.from_bytes(file.read(2), 'big')
        file.seek(1, os.SEEK_CUR)  # Pula o byte de remoção


    switch_led(file, seek_anterior, seek_atual)
    file.seek(seek_atual+2, os.SEEK_SET)
    new_record_encoded = (record + '@' * (record_length - new_record_length)).encode('utf-8')
    file.write(new_record_encoded)
    print(f'Local: offset = {seek_atual} bytes (0x{seek_atual:x})\n')

def remove_record(file, id: str) -> None:
    '''
    Remove um registro do arquivo aberto `file` baseado no `id` e
    atualiza a LED do arquivo corretamentamete de forma que os ponteiros
    fiquem corretos e com os tamanhos dos registros disponíveis ordenados de forma
    crescente.
    Args:
        file: arquivo aberto
        id: id do registro a ser removido
    '''
    # Primeiro vamos localizar o seek do arquivo onde está o id
    print(f'Remoção do registro de chave "{id}"')
    seek_removed_record = search_by_id(file, id)[0]
    if seek_removed_record == -1:
        print('Erro: registro nao encontrado!\n')
        return

    # Agora vamos ler o tamanho do registro
    file.seek(seek_removed_record, os.SEEK_SET)
    removed_record_length = file.read(2)
    removed_record_length = int.from_bytes(removed_record_length, 'big')

    # Vamos marcar o byte de remoção
    file.write(b'*')

    # Agora vamos atualizar a LED
    # A LED está com as posições dos seeks ordenados de acordo com o tamanho dos registros já removidos
    # de forma crescente
    # Portanto, vamos ler a led até encontrar um tamanho de registro maior que o tamanho do registro removido
    # e vamos inserir o seek do registro removido na posição correta
    file.seek(0, os.SEEK_SET)
    led = []
    offset = int.from_bytes(file.read(4), 'big', signed=True)
    while offset != -1:
        file.seek(offset, os.SEEK_SET)
        length = int.from_bytes(file.read(2), 'big')
        led.append((offset, length))
        file.seek(1, os.SEEK_CUR)  # Pula o byte de remoção
        offset = int.from_bytes(file.read(4), 'big', signed=True)
    
    # Agora vamos inserir o seek do registro removido na posição correta
    new_led = []
    inserted = False
    for offset, length in led:
        if not inserted and length > removed_record_length:
            new_led.append((seek_removed_record, removed_record_length))
            inserted = True
        new_led.append((offset, length))

    if not inserted:
        new_led.append((seek_removed_record, removed_record_length))
    
    # Atualiza a LED no arquivo
    file.seek(0, os.SEEK_SET)
    if not led:  # Caso inicial: LED está vazia
        file.write(seek_removed_record.to_bytes(4, 'big', signed=True))
        file.seek(seek_removed_record + 3, os.SEEK_SET)
        file.write((-1).to_bytes(4, 'big', signed=True))
    else:
        for i, (offset, length) in enumerate(new_led):
            file.seek(offset + 3, os.SEEK_SET)
            if i + 1 < len(new_led):
                file.write(new_led[i + 1][0].to_bytes(4, 'big', signed=True))
            else:
                file.write((-1).to_bytes(4, 'big', signed=True))
        file.seek(0, os.SEEK_SET)
        file.write(new_led[0][0].to_bytes(4, 'big', signed=True))
    
    print(f'Registro removido! ({removed_record_length} bytes)')
    print(f'Local: offset = {seek_removed_record} bytes (0x{seek_removed_record:x})\n')

def get_operation_by_file() -> list:
    '''
    Retorna uma lista de operações possíveis para o arquivo aberto

    Returns:
        list: lista de operações
    '''

    try:
        file_operations = argv[2]
    except:
        print('Nenhum arquivo de operações foi informado.')
        exit(1)
    
    with open(file_operations, 'r') as operations_file:
        operations = operations_file.readlines()
    
    operations = [{'operation':operation[0], 'input':operation[2:].replace('\n', '')} for operation in operations]
    return operations

def compress_file(file):
    '''
    Compacta o arquivo aberto `file` removendo os registros logicamente removidos e os registros
    que estão com fragmentação interna determinado por '@' no final do registro.
    Args:
        file: arquivo aberto
    '''
    buffer_file_name = 'filmes_buffer.txt'
    
    with open(buffer_file_name, 'wb') as buffer_file:
        # Escreve a cabeça da LED no arquivo buffer
        buffer_file.write((-1).to_bytes(4, 'big', signed=True))
        
        file.seek(4, os.SEEK_SET)  # Pula a cabeça da LED no arquivo original
        record_length_bytes = file.read(2)
        
        while record_length_bytes:
            record_length = int.from_bytes(record_length_bytes, 'big')
            record = file.read(record_length)
            
            if record[0:1] != b'*':  # Ignorar registros logicamente removidos
                # Remove fragmentação interna ('@')
                clean_record = record.decode('utf-8').rstrip('@').encode('utf-8')
                clean_record_length = len(clean_record)
                
                # Escreve o registro no arquivo buffer
                buffer_file.write(clean_record_length.to_bytes(2, 'big'))
                buffer_file.write(clean_record)
            
            record_length_bytes = file.read(2)
    
    # Fecha o arquivo original
    file.close()
    
    # Remove o arquivo original e renomeia o buffer
    os.remove('filmes.dat')
    shutil.move(buffer_file_name, 'filmes.dat')

def main():
    try:
        flag = argv[1]
    except IndexError:
        print('Nenhuma flag foi informado.')
        exit(1)
    
    with open('filmes.dat', 'rb+') as file:
        if flag == '-p':
            print(to_string_led(file))
            print('A LED foi impressa com sucesso!')
        elif flag == '-e':
            operations = get_operation_by_file()
            for operation in operations:
                if operation['operation'] == 'b':
                    print(f'Busca pelo registro de chave "{operation["input"]}"')
                    result = search_by_id(file, operation['input'])
                    if result[0] == -1:
                        print(result[1])
                    else:
                        registro_encoded = result[1].encode('utf-8')
                        registro_length = len(registro_encoded)
                        print(result[1], f'({registro_length} bytes)')
                        print(f'Local: offset = {result[0]} bytes (0x{result[0]:x})\n')
                elif operation['operation'] == 'i':
                    insert_record(file, operation['input'])
                elif operation['operation'] == 'r':
                    remove_record(file, operation['input'])
                else:
                    print(f'Operação {operation["operation"]} não existe.')
            print(f'As operações do arquivo {argv[2]} foram executadas com sucesso!')
        elif flag == '-c':
            print('Compactando arquivo...')
            compress_file(file)
            print('Compactação concluída!')
        else:
            print(f'Flag {flag} não existe.') 


if __name__ == '__main__':
    main()
