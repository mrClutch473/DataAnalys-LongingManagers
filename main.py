import pandas as pd
import numpy as np
import pprint

#записываем все месяцы из файла
month = ['Ноябрь 2022', 'Декабрь 2022', 'Декабрь 2022', 'Январь 2023', 'Февраль 2023', 'Март 2023', 'Апрель 2023', 'Май 2023', 'Июнь 2023', 'Июль 2023', 'Август 2023', 'Сентябрь 2023', 'Октябрь 2023', 'Ноябрь 2023',
         'Декабрь 2023', 'Январь 2024', 'Февраль 2024']

#обрезаем до 2023 года
month2023 = month[3:len(month)-2]

k_ids = ['K1_1', 'K1_2', 'k2_1', 'k2_2']


def number_converter(num): # функция для правильного преобразования элементов в тип данных float

    if pd.isna(num) or num == '': #[ '', , ]:
        return 0.0
    elif num in ['стоп','end']:
        return -1.0
    elif num == 'в ноль':
        return -2.0
    else:
        t_num = str(num).replace('\xa0', '').replace(' ', '').replace(',', '.')
        return float(t_num)


def build_matrix(): # функция для создания матрицы для менеджеров
    matrix = np.empty((5, 13), dtype=object) #создаём матрицу 5 на 13
    for c in range(1,13): # при этом первую строку мы заполняем месяцами
        matrix[0][c] = month2023[c-1]
    for r in range(1,5): # а первый столбик заполняем коэффициентами
        matrix[r][0] = k_ids[r-1]
    for i in range(1,5): # отсальное заполняем пустыми списками
        for j in range(1,13):
            matrix[i][j] = []
    return matrix

def get_id_by_month(matr, el): # функция для получения индекса определённого месяца
    for c in range(1, 13):
        if matr[0][c] == el:
            return c
    return None



# считывание данных из файлов
financial_data = pd.read_csv('financial_data.csv')
prolongations = pd.read_csv('prolongations.csv')

# создание спсиков и словарей для дальнейшей работы
managers = []
with_managers = {}
ids = prolongations['id']

for manager in prolongations['AM']:
    if managers.count(manager) == 0 and manager != 'без А/М':
        managers.append(manager)
        with_managers[manager] = build_matrix()


for_all = {}





for index,row in financial_data.iterrows(): # проходимся по всем элементам из файла financial_data
    for i in range(3, len(month)-2): # берём только месеца 2023 года

        cur_manager = row['Account'] # сохраняем имя менеджера который проводил пролонгацию

        t_prev = 0.0
        i_2 = 2
        while True: # данная система нужна для того чтобы взять нужный элемент(предыдущий при записи в ноль, или при завершении на слове стоп и end)
            try:
                t_prev = number_converter(row[month[i-i_2]])
                if t_prev!=-2.0:
                  break
                else:
                    i_2+=1
            except:
                t_prev = 0.0
                break

        t_main = 0.0
        i_1 = 1
        while True: # здесь так же берётся элемент по прошлой системе
            try:
                t_main = number_converter(row[month[i - i_1]])
                if t_main != -2.0:
                    break
                else:
                    i_1 += 1
            except:
                t_main = 0.0
                break

        t_next = 0.0
        i_0 = 0
        while True: # в результате получаем три значения: для текущего месяца, для предыдущего и для следующего месяца
            try:
                t_next = number_converter(row[month[i - i_0]])
                if t_next != -2.0:
                    break
                else:
                    i_0 += 1
            except:
                t_next = 0.0
                break

        if t_main == -1.0 or t_prev == -1.0 or t_next == -1.0: # пропуск значения при слове стоп или end
            continue

        if t_main != 0.0: # проверяем есть ли отгрузка в текущем месяце

            if cur_manager in managers: # проверяем есть ли менеджер в нашем списке(проверка на лишние значения по типу 'без менеджера')
                mtr = with_managers[cur_manager]
                r = 1
                c = get_id_by_month(mtr, month[i])

                mtr[r][c].append(t_main) # с помощью данной системы элемент добавляется к текущему менеджеру в список под правильным месяцем и правильным коэфицентом

            try:
                for_all['k1_'+str(month[i]+'_1')].append(t_main) # здесь элемент добавляется не по менеджеру, это нужно для определения общих показателей по отделу
                # при этом данные сохраняются немного по другому, они записываются в качестве ключа с текущим коэфицентом и месяцем
            except:
                for_all['k1_' + str(month[i] + '_1')] = [] # это проверка нужна для того чтобы создать список по данному ключу в первый раз
                for_all['k1_' + str(month[i] + '_1')].append(t_main)

        if t_main != 0.0 and t_next != 0.0: # проверка на наличие отгрузки в текущем месяце и в следующем, для определения К1
            # система для записи данных здесь повторяется в точности как и в предыдущем примере
            if cur_manager in managers:
                mtr = with_managers[cur_manager]
                r = 2
                c = get_id_by_month(mtr, month[i])

                mtr[r][c].append(t_main)

            try:
                for_all['k1_'+str(month[i]+'_2')].append(t_main)
            except:
                for_all['k1_' + str(month[i] + '_2')] = []
                for_all['k1_' + str(month[i] + '_2')].append(t_main)

        if t_prev != 0.0 and t_main == 0.0: # проверка на наличие отгрузки в предыдущем месяцем и отсутсвие в текущем, для К2

            if cur_manager in managers:
                mtr = with_managers[cur_manager]
                r = 3
                c = get_id_by_month(mtr, month[i])

                mtr[r][c].append(t_prev)

            try:
                for_all['k2_'+str(month[i]+'_1')].append(t_prev)
            except:
                for_all['k2_' + str(month[i] + '_1')] = []
                for_all['k2_' + str(month[i] + '_1')].append(t_prev)

        if t_prev != 0.0 and t_main == 0.0 and t_next != 0.0: # проверка на наличие отгрузки в предыдущем, отсутсвие в текущем и наличием в следующем для К2

            if cur_manager in managers:
                mtr = with_managers[cur_manager]
                r = 4
                c = get_id_by_month(mtr, month[i])

                mtr[r][c].append(t_prev)

            try:
                for_all['k2_'+str(month[i]+'_2')].append(t_prev)
            except:
                for_all['k2_' + str(month[i] + '_2')] = []
                for_all['k2_' + str(month[i] + '_2')].append(t_prev)




# Создание списков для записи в них данных для всего отдела
k1_monthly = {}
k2_monthly = {}
k1_year = {
    '1':0.0,
    '2':0.0
}
k2_year = {
    '1':0.0,
    '2':0.0
}
for key in list(for_all.keys()): # проверяем каждый ключ из нашего списка в котором хранятся данные для всего отдела
    key_split = key.split('_') # разделяем по нижнему подчеркиванию чтобы разделить ключ на составляющие
    if key_split[2] == '1': # проверяем что данный ключ относиться к первой части неважно какого коэффициента или месяца

        for new_key in list(for_all.keys()): # ещё раз проходимся по словарю
            new_key_split = new_key.split('_')
            # проверяем совпадение коэфицента и месяца и различия частей
            if key_split[0] == new_key_split[0] and key_split[1] == new_key_split[1] and key_split[2] != new_key_split[2]:
                if key_split[0] == 'k1':
                    # записываем данные в словарь для К1
                    k1_monthly[key_split[1]] = sum(for_all[new_key])/sum(for_all[key])
                else:
                    # записываем данные в словарь для К2
                    k2_monthly[key_split[1]] = sum(for_all[new_key]) / sum(for_all[key])
                    # суть в том что словарь содержит в себе ключи в формате: Коэфицент_Месяц_Часть
                    # и для того чтобы посчитать коэффициент К1 надо взять суму к1_текущегоМесяца_2 и разделить на суму к1_текущегоМесяца_1
    if key_split[0] == 'k1':
        #здесь записываются данные для расчета коэффициентов для всего отдела
        # система такая же как и в прошлом примере
        if key_split[2] == '1':
            k1_year['1'] += sum(for_all[key])
        else:
            k1_year['2'] += sum(for_all[key])
    else:
        # то же самое но для К2
        if key_split[2] == '1':
            k2_year['1'] += sum(for_all[key])
        else:
            k2_year['2'] += sum(for_all[key])

#расчет годовых коэффициентов
k1_year_general = k1_year['2']/k1_year['1']
k2_year_general = k2_year['2']/k2_year['1']

print('Расчёты коэффициентов для всего отдела в течении года: ')

# Создаём DataFrame на основе предыдущих данных
k_year_general_df = pd.DataFrame({
    'K1': k1_year_general,
    'K2': k2_year_general
}, index=['Весь отдел'])

pprint.pprint(k_year_general_df)





k_general_monthly = {}

#записываем данные для каждого месяца для всего отдела - коэффициент К1
while True:
    try:
        k_general_monthly['K1'] = [k1_monthly[m] for m in month2023]
        break
    except KeyError as e:
        print(str(e))

#также записываем данные для каждого месяца для всего отдела - коэффициент К1
# но здесь будут встречаться нулевые значения и чтобы не поймать ошибку с ключами немного изменяем систему
while True:
    try:
        temp_list = []
        for m in month2023:
            if m not in list(k2_monthly): # проверка на нулевой коэффициент
                k2_monthly[m] = 0.0
            temp_list.append(k2_monthly[m])
        k_general_monthly['K2'] = temp_list
        break
    except KeyError as e:
        print(str(e))


print('Расчёты помесячных коэффициентов для всего отдела: ')

# Создаём DataFrame для всего отдела по месяцам
k_general_monthly_df = pd.DataFrame({
            'K1': [k1_monthly[m] for m in month2023],
            'K2': [k2_monthly[m] for m in month2023]
        }, index= month2023)

pprint.pprint(k_general_monthly_df)


print('Рассчет данных для менеджеров: ')

# далее идёт расчёт по каждому менеджеру
man_k_monthly = {}

for manager in managers: # берём каждого менеджера
    mtr = with_managers[manager] # считываем матрицу для менеджера
    temp_d1 = {}
    temp_d2 = {}
    for mon in month2023: #проходимся по каждому месяцу
        m_id = get_id_by_month(mtr, mon) # получаем индекс текующего месяца
        try:
            temp_d1[mon] = sum(mtr[2][m_id])/sum(mtr[1][m_id]) # считаем К1
            # суть в том что матрица выглядит в формате:
            #     Месяцы .................
            # К1  []  []  []  [] ...
            # К2  ...
            # К3  ...
            # К4  ...
            # Поэтому для подсчета например коэффициента К1 надо взять суму из списка по строке К2 за текщий месяц,
            # а после разделить на сумму списка по строке К1 за текущий месяц
        except:
            temp_d1[mon] = 0.0 # также нужно обработать исключение деление на ноль
        try:
            # та же самая система и для К2, только нужно делаить строки К4 на К3
            temp_d2[mon] = sum(mtr[4][m_id]) / sum(mtr[3][m_id])
        except:
            temp_d2[mon] = 0.0
    man_k_monthly[manager] = {
        'K1': temp_d1,
        'K2': temp_d2
    }

k1_data = {}
for manager, coefficients in man_k_monthly.items():
    k1_data[manager] = coefficients['K1'] # записываем элементы в новый словарь

df_k1 = pd.DataFrame(k1_data).T # транспонируем матрицу чтобы менеджеры стали строками а месяцы столбами
df_k1 = df_k1[month2023]

# Далее такая же система для К2
k2_data = {}
for manager, coefficients in man_k_monthly.items():
    k2_data[manager] = coefficients['K2']

df_k2 = pd.DataFrame(k2_data).T
df_k2 = df_k2[month2023]

print('для кофициентов K1:')
pprint.pprint(df_k1)

print('для кофициентов K2:')
pprint.pprint(df_k2)

k_manager_general = {}

# далее идёт подсчёт каждого менеджера по месяцам в течении всего года
for manager in managers:
    mtr = with_managers[manager] # считываем матрицу
    t_k1 = 0
    t_k2 = 0
    t_k3 = 0
    t_k4 = 0
    for i in range(1,13): # считываем все элементы по каждому месяцу
        t_k1 += sum(mtr[1][i])
        t_k2 += sum(mtr[2][i])
        t_k3 += sum(mtr[3][i])
        t_k4 += sum(mtr[4][i])

    # расчитываем коэффициенты
    try:
        k1_man = t_k2/t_k1
    except:
        k1_man = 0.0

    try:
        k2_man = t_k4/t_k3
    except:
        k2_man = 0.0

    #записываем словарь
    k_manager_general[manager] = {
        'K1': k1_man,
        'K2': k2_man
    }

print('Общий за год: ')

# Создаём DateFrame для всего года по месяцам для менеджеров, также транспонируем для того чтобы поменять местами менеджеров и месяцы
k_manager_year_df = pd.DataFrame(k_manager_general).T
print(k_manager_year_df)

# создаём файл для записи данных в Эксель
with pd.ExcelWriter('final_otchet.xlsx') as writer:
    #создаём элементы для записи, при этом округляем значения до второго символа
    k_monthly_no_manager = (k_general_monthly_df * 100).round(2)
    k_year_no_manager = (k_year_general_df * 100).round(2)

    k_monthly_manager_k1 = (df_k1 * 100).round(2)
    k_monthly_manager_k2 = (df_k2 * 100).round(2)

    k_year_manager = (k_manager_year_df * 100).round(2)


    # Записываем данные в файл
    k_monthly_no_manager.to_excel(writer, sheet_name='Отчет без менеджера')
    k_year_no_manager.to_excel(writer, sheet_name='Отчет без менеджера_год')
    k_monthly_manager_k1.to_excel(writer, sheet_name='Отчет с менеджерами к1')
    k_monthly_manager_k2.to_excel(writer, sheet_name='Отчет с менеджерами к2')
    k_year_manager.to_excel(writer, sheet_name='Отчет с менеджерами за год')



print("Отчет создан!")