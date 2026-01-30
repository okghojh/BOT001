from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler
import requests, os, json, re, time
from io import BytesIO
from datetime import datetime
import sqlite3

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    info = update.message
    
    if not info:
        info = update.edited_message
        
    un = str(info.from_user.name)
    idc = info.chat.id
    id = info.from_user.id
    fname = info.from_user.first_name
    idm = info.message_id
    tipo = info.chat.type

    if tipo == 'private':
        adicionar_bot(id,fname,un)

    keyboard = [
    [InlineKeyboardButton("➕ Me adicione ao seu grupo", url="https://t.me/renneopyu")]
]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        """🔍 <b>Comandos disponíveis:\n
🌐 <code>/url URL</code> - Analisar URL completa
🔗 <code>/ur URL</code> - Versão curta do comando
⚡ <code>/u URL</code> - Comando mais rápido

💬 Ou simplesmente envie qualquer mensagem - Farei uma busca automática!\n
📝 Qualquer mensagem enviada será usada para busca\n
Canal: hhttps://t.me/Theyreallcrooked: https://t.me/renneopyu
👥 Quer me usar em um grupo? Me adicione!</b>""",
        parse_mode='HTML',
        reply_markup=reply_markup, reply_to_message_id=idm
    )


def con():

    conn = sqlite3.connect("Bot_free.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY,
        nome TEXT,
        user TEXT,
        qtd INTEGER DEFAULT 0
    )
    """)
    conn.commit()

    return conn, cursor


def adicionar_bot(user_id, nome, username):
    conn, cursor = con()
    cursor.execute("SELECT id FROM usuarios WHERE id = ?", (user_id,))
    existe = cursor.fetchone()

    if existe:
        pass
    else:
        cursor.execute(
            "INSERT INTO usuarios (id, nome, user, qtd) VALUES (?, ?, ?, ?)",
            (user_id, nome, username, 0)
        )
        conn.commit()



async def tudo(update: Update, context: ContextTypes.DEFAULT_TYPE):

    info = update.message
    
    if not info:
        info = update.edited_message
        
    un = str(info.from_user.name)
    idc = info.chat.id
    id = info.from_user.id
    fname = info.from_user.first_name
    idm = info.message_id
    tipo = info.chat.type
    ung = str(info.chat.username)

    padrao = [[InlineKeyboardButton(" DELETA 🚮", callback_data='delete')]]
    enviap = InlineKeyboardMarkup(padrao)

    dois = [[InlineKeyboardButton("LOGIN:SENHA", callback_data='LOGIN')],[InlineKeyboardButton("URL:LOGIN:SENHA", callback_data='URL')],[InlineKeyboardButton(" DELETA 🚮", callback_data='delete')]]
    doist = InlineKeyboardMarkup(dois)

    if tipo == 'private':
        adicionar_bot(id,fname,un)

    while True:
        
        if tipo != 'private':
            if not re.match(r'/url|/ur|/u|^www\.|^https?://', info.text.lower()):
                return

        url = info.text.lower()

        url = re.sub(r'/url|/ur|/u|https?://|www\.','', url).strip()
        url = re.sub(r'^www\.|^login\.','', url).strip()
        url = re.sub(r':.*','', url).strip()

        if len(url) < 3:

            await context.bot.send_message(chat_id=idc, text=f'''<b>
⚠️  3 CARACTERES É O MÍNIMO
                                           
❌  3 CHARACTERS IS THE MINIMUM
</b>
''',parse_mode='HTML', reply_to_message_id=idm)
            return
        
        if url.count('/') > 0:
            url = url.split('/')[0]

        if len(url) > 55:
            if url.count('/') == 0:
                url = url[:55]

        anome = re.sub(r'\s+',' ', url)
        prov = ''

        if len(anome.split(' ')) > 1:
            anome =  ' '.join(anome.split(' ')[:2])
            anome, prov = anome.split(' ')
            if '@' not in prov:
                anome = f'{anome}_@{prov}'

        dd = datetime.now()
        now = time.time()

        print(f'URL: {url} Data: {dd.strftime("%d/%m/%Y, %H:%M:%S")} | {un} | {idc} | {ung}')

        if '_' not in anome:
            anome = f'{anome}_{prov}-'

        ap = [ap for ap in os.listdir('files') if anome in ap]

        if len(ap) > 0 and len(ap) < 2:

            total = int(re.sub(r'\D','', ap[0].split('_')[1]))

            await context.bot.send_message(chat_id=idc, text=f'''<b>=>
☑️  URL: <code>{url}</code>

🧵  LINHAS / ROWS: <code>{total:,}</code>

TEMPO: <code>{time.time() - now:.2f}</code>

FIXO: {ap[0]} | {idm}
</b>

    ''',parse_mode='HTML', reply_to_message_id=idm, reply_markup=doist)

            break

        try:

            u = f'https://ulpcloud.site/url?k=WCjWLueQo596P03tFr8Q&q={url}&t=1'

            he = {'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:141.0) Gecko/20100101 Firefox/141.0'}

            now = time.time()

            r = requests.get(u, timeout=15, headers=he)
    
            if r.status_code == 200:
                try:
                    nome = r.headers['Content-Disposition'].split('filename=')[1].replace('"','')
                except:

                    await context.bot.send_message(chat_id=idc, text=f'''<b>
🔎  URL: <code>{url}</code>

⚠️  NÃO ENCONTRADO ERX
❌  SEARCH NOT FOUND

TEMPO: <code>{time.time() - now:.2f}</code>

</b>
''',parse_mode='HTML', reply_to_message_id=idm)
                    return
                
                total = int(re.sub(r'\D','', nome.split('_')[1]))

                #total = int(nome.split('-')[1].replace('.txt','').replace('"',''))

                with open(f'files/{nome}','w', encoding='utf-8') as ss:
                    ss.write(r.text)

                await context.bot.send_message(chat_id=idc, text=f'''<b>=>
☑️  URL: <code>{url}</code>

🧵  LINHAS / ROWS: <code>{total:,}</code>

TEMPO: <code>{time.time() - now:.2f}</code>

FIXO: {nome} | {idm}
</b>
''',parse_mode='HTML', reply_to_message_id=idm, reply_markup=doist)
                

            elif r.status_code == 404:

                await context.bot.send_message(chat_id=idc, text=f'''<b>
🔎  URL: <code>{url}</code>

⚠️  NÃO ENCONTRADO
❌  SEARCH NOT FOUND

TEMPO: <code>{time.time() - now:.2f}</code>

</b>
''',parse_mode='HTML', reply_to_message_id=idm)

            break

        except Exception as e:
            er = str(e)
            print('Error', e)
            break

async def Botoes(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    try:

        info = update.callback_query
        id = info.from_user.id
        idc = info.message.chat.id
        typ = info.message.chat.type
        mtext = str(info.message.text)
        un = info.from_user.username

    except Exception as e:
        message = f"<b> ⚠️ BOT ONLINE !!!\n⚠️\n</b>"
        await context.bot.send_message(chat_id=update.effective_chat.id, text=message, parse_mode='HTML')
        return

    padrao = [[InlineKeyboardButton(" DELETA 🚮", callback_data='delete')]]
    enviap = InlineKeyboardMarkup(padrao)

    option = info.data.split(' ')

    try:

        idx = str(info.message.reply_to_message.from_user.id)

    except Exception as e:

        if typ == 'private':
            idx = id
        else:
            await info.answer(
            text="""⚠️   VOCÊ NãO ENVIOU DA MENSAGEM\n
⚠️  YOU DO NOT OWNER THE MESSAGE""",
            show_alert=True,
            cache_time=0)
            return

    if option[0] == 'URL':

        if int(idx) != int(id):
            await info.answer(
            text="""⚠️   VOCÊ NãO ENVIOU DA MENSAGEM\n
⚠️  YOU DO NOT OWNER THE MESSAGE""",
            show_alert=True,
            cache_time=0)
            return
        
        try:
            await info.message.delete()
        except:
            return
        
        file, idm = mtext.split('FIXO: ')[1].split(' | ')
        
        mtext = '<b>'+mtext+'\n\nURL:LOGIN:SENHA</b>'

        try:
            
            await context.bot.send_document(chat_id=idc, caption=mtext, reply_markup=enviap, reply_to_message_id=idm, document=f'files/{file}', parse_mode='html',
            read_timeout=120,
            write_timeout=120)
            
        except Exception as e:
            message = f"<b>⚠️  Algum Erro !!!\n\n⚠️  Error file !!!\nURL:LOGIN:SENHA\n{e}</b>"
            with open('error_bot_free.txt','a',encoding='utf-8') as p:
                p.write(f'{e} | {file} \n')
            await context.bot.send_message(chat_id=idc, text=message, parse_mode='HTML')
            return


# PARTE LOGIN:SENHA ####################

    elif option[0] == 'LOGIN':

        if int(idx) != int(id):
            await info.answer(
            text="""⚠️   VOCÊ NãO ENVIOU DA MENSAGEM\n
⚠️  YOU DO NOT OWNER THE MESSAGE""",
            show_alert=True,
            cache_time=0)
            return
        
        try:
            await info.message.delete()
        except:
            pass

        file, idm = mtext.split('FIXO: ')[1].split(' | ')
        mtext = '<b>'+mtext+'\n\nLOGIN:SENHA</b>'

        try:
            with open(f'files/{file}','r', errors='replace', encoding='utf-8') as dd:

                ff =  list(filter(None,
                        (map(lambda x: f'{x.split(':')[1]}:{x.split(':')[2]}' if len(x.split(':')) == 3 else None, dd)
                    )
                ))

            fila = BytesIO(''.join(ff).encode('utf-8'))

            fila.name = file

            await context.bot.send_document(chat_id=idc, caption=mtext, reply_markup=enviap, reply_to_message_id=idm, document=fila, parse_mode='html',
            read_timeout=120,
            write_timeout=120)

        except Exception as e:
            with open('error_bot_free.txt','a',encoding='utf-8') as p:
                p.write(f'{e} | {file} \n')
            message = f"<b>⚠️  Algum Erro !!!\n\n⚠️  Error file !!!LOGIN:SENHA\n {e}</b>"
            await context.bot.send_message(chat_id=idc, text=message, parse_mode='HTML')
            return

    elif option[0] == 'delete':

        if typ  == 'private':
            idx = info.from_user.id
        
        if int(id) == 1268314769 or int(idx) == int(id):

            try:
                await info.message.delete()
                return
            except Exception as e:
                er = str(e)

                if 'Message to delete not found' in er:
                    message = f"<b>⚠️  Bot LIGADO !!!\n\n⚠️  Bot ON AGAIN !!!\n</b>"
                    await context.bot.send_message(chat_id=idc, text=message, parse_mode='HTML')
                    return
                
                return
            
        await info.answer(
            text="⚠️ Você Não Tem Permissão Para Deleta",
            show_alert=True,
            cache_time=0)

def main():

    TOKEN = token()

    if not TOKEN:
        print('TOKEN Não é válido - Not valid\n')
        return

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(CommandHandler("url", tudo))
    app.add_handler(CommandHandler("ur", tudo))
    app.add_handler(CommandHandler("u", tudo))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, tudo))
    app.add_handler(CallbackQueryHandler(Botoes))

    print("Bot rodando...")
    app.run_polling()


def token():

    if not os.path.exists('token.json'):

        with open('token.json','w') as ww:
            ww.write('{"token": "here-aqui-token"}')

        return False

    if os.path.exists('token.json'):

        with open('token.json','r') as rr:

            TOKEN = json.load(rr)['token']

        if 'here-aqui-token' == TOKEN:
            return False

        return TOKEN


if __name__ == "__main__":
    try:
        os.system('title Bot Free CLOUD')

        os.makedirs('files',exist_ok=True)

        main()

    except:
        print('Parou - Reiniciar | Restart Stop')





เปลี่ยนทีอ่านข้อมูลไฟล์
มาอ่านในนี้แทน
-- Configuration ---
TELEGRAM_BOT_TOKEN = "8232784437:AAH_Sj4O91GK0L16EK5gO-rynNVs4rUzw7w"
FOLDER_IDS = [
    "1yD4OLoJ3YtaXd2tPH08xlzKLrLMK7S3G",
    "19Hge4N0K4Q1B2ci60ymRy1wjOC1iILE1",
    "1zfRPLPCy-TYTknd32qVAsLtV8iQsdMav"
]
CLIENT_CONFIG = {"installed":{"client_id":"294951351386-0b6kdt2jd7ag9esh9u04jkmfpvq88nvv.apps.googleusercontent.com","project_id":"logical-fort-485920-b7","auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","auth_provider_x509_cert_url":"https://www.googleapis.com/oauth2/v1/certs","client_secret":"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","redirect_uris":["http://localhost"]}}
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']




def adicionar_bot(user_id, nome, username):
    conn, cursor = con()
    cursor.execute("SELECT id FROM usuarios WHERE id = ?", (user_id,))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO usuarios (id, nome, user, qtd) VALUES (?, ?, ?, ?)",
            (user_id, nome, username, 0)
        )
        conn.commit()
    conn.close()

# --- Google Drive Services ---
def get_drive_service():
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            return None
    return build('drive', 'v3', credentials=creds)

def process_file_content(service, file_id, file_name, url_to_search):
    try:
        request = service.files().get_media(fileId=file_id)
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        fh.seek(0)
        content = fh.read().decode('utf-8', errors='ignore')
        results = []
        for line in content.splitlines():
            if url_to_search.lower() in line.lower():
                match = re.search(r":([^:/]+:[^:/\s]+)", line)
                if match:
                    results.append(match.group(1).strip())
        return results
    except Exception:
        return []
        
        พร้อมแปลเป็นภาษาไทย
        ทั้งหมด
        