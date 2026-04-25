const { Client, GatewayIntentBits, SlashCommandBuilder } = require('discord.js');
const mysql = require('mysql2');
const config = require('./config.json');

const client = new Client({ intents: [GatewayIntentBits.Guilds] });

const db = mysql.createConnection(config.db);

client.once('ready', () => {
    console.log(`Botas prisijungė kaip ${client.user.tag}`);
});

// Komandos registracija
client.on('ready', async () => {
    const data = [
        new SlashCommandBuilder()
            .setName('importas')
            .setDescription('Sukurti auto kodą')
            .addStringOption(option =>
                option.setName('spawncode')
                    .setDescription('Mašinos spawn code')
                    .setRequired(true))
            .addStringOption(option =>
                option.setName('plate')
                    .setDescription('Numeriai')
                    .setRequired(true))
            .addUserOption(option =>
                option.setName('gavejas')
                    .setDescription('Kam skirta')
                    .setRequired(true))
    ];

    await client.application.commands.set(data, config.guildId);
});

// Komandos veikimas
client.on('interactionCreate', async interaction => {
    if (!interaction.isChatInputCommand()) return;

    if (interaction.commandName === 'importas') {
        const spawncode = interaction.options.getString('spawncode');
        const plate = interaction.options.getString('plate');
        const gavejas = interaction.options.getUser('gavejas');

        const code = 'ZENOX-' + Math.floor(1000 + Math.random() * 9000);

        db.query(
            'INSERT INTO imports (code, spawncode, plate, used) VALUES (?, ?, ?, 0)',
            [code, spawncode, plate],
            (err) => {
                if (err) {
                    console.error(err);
                    return interaction.reply({ content: 'DB klaida', ephemeral: true });
                }

                interaction.reply({
                    content: `✅ Sukurtas kodas: **${code}**\n🚗 Auto: ${spawncode}\n🔑 Numeriai: ${plate}\n👤 Skirta: ${gavejas}`,
                    ephemeral: false
                });
            }
        );
    }
});

client.login(config.token);