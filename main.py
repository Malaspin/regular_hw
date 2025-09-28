import re
import aiofiles
import asyncio

pattern = r'(\+7?|8)?\s?(\()?(\d{3})(\))?\s?\-?(\d{3})\s?\-?(\d{2})\s?\-?(\d{2})\s?(\()?(доб\.)?\s?(\d{4})?(\))?'
regular_pattern = re.compile(pattern, re.IGNORECASE)
sub_string = r'\1(\3)\5-\6-\7 \9\10'

async def read_file():
    async with aiofiles.open('phonebook_raw.csv', 'r', encoding='utf-8') as file:
        data = await file.readlines()
        return data

async def rebild_data(data):
    end_list = []
    for contact in data:
        contact_split = contact.strip().split(',')
        correct_fio = (' '.join(contact_split[0:3])).split(' ')
        interim_list = []
        for i in correct_fio[0:3]:
            not_new_string = i.strip()
            interim_list.append(not_new_string)
        for i in contact_split[3:]:
            number = regular_pattern.search(i)
            if number:
                correct_number = regular_pattern.sub(sub_string, i)
                interim_list.append(correct_number)
            else:
                not_new_string = i.strip()
                interim_list.append(not_new_string)
        end_list.append(interim_list)
    return end_list

async def merg_data(end_list):
    merg = {}
    for row in end_list:
        key = (row[0], row[1])
        if key not in merg:
            merg[key] = row
        else:
            for i in range(2, len(row)):
                if not merg[key][i] and row[i]:
                    merg[key][i] = row[i]
    result_list = list(merg.values())
    return result_list

async def write_file(result_list):
    async with aiofiles.open('new_phonebook.csv', 'w', encoding='utf-8') as file:
        for i in result_list:
            str_ = (','.join(i))+'\n'
            await file.write(str_)

async def main():
    data = await read_file()
    rebild= await rebild_data(data)
    merged = await merg_data(rebild)
    await write_file(merged)


if __name__ == '__main__':
    asyncio.run(main())