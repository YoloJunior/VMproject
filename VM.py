import streamlit as st
import numpy as np
import plotly.graph_objects as go
import scipy.io.wavfile as wav
import io

# --- НАЛАШТУВАННЯ СТОРІНКИ ---
st.set_page_config(layout="wide", page_title="Цифрова обробка сигналів: Теорія та Практика")

st.title("Цифрова обробка сигналів: Від теорії до практики")
st.markdown("""
**Мета роботи:** Дослідження математичних основ перетворення аналогових сигналів у цифрову форму, 
аналіз похибок квантування, стійкості інтерфейсів передачі даних та методів модуляції.
""")

tab_intro, tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8,tab_theory = st.tabs([
    "Вступ",
    "1. Дискретизація", 
    "2. Квантування", 
    "3. Інтерфейси",
    "4. Аудіо (PCM)",
    "5. Модуляція",
    "6. Цифрова фільтрація",
    "7. Математична згортка",
    "8. Спектральний аналіз",
    "Теоретичний довідник",
])

# --- ВКЛАДКА ВСТУП ---
with tab_intro:
    st.header("Вступ: Фундаментальні поняття")
    
    col_i1, col_i2 = st.columns([1, 1])
    
    with col_i1:
        st.subheader("Визначення Сигналу")
        st.write("""
        Сигнал — це фізична величина, що змінюється в часі або просторі та несе інформацію. 
        З математичної точки зору, сигнал — це функція f(t).
        """)
        
        st.markdown("#### 1. Аналоговий (Неперервний) сигнал")
        st.write("""
        Визначений для будь-якого моменту часу t. Може приймати будь-яке значення з нескінченної множини.
        Це відображення множини дійсних чисел на множину дійсних чисел:
        """)
        st.latex(r"x(t): \mathbb{R} \to \mathbb{R}")
        st.info("Приклад: Напруга на виході мікрофона, температура повітря.")

    with col_i2:
        st.markdown("#### 2. Цифровий (Дискретний) сигнал")
        st.write("""
        Визначений лише у конкретні моменти часу t_n і може приймати значення лише з обмеженої множини (рівні квантування).
        Це послідовність чисел:
        """)
        st.latex(r"x[n]: \mathbb{Z} \to \{0, 1, ..., L-1\}")
        st.info("Приклад: MP3-файл, потік даних через HDMI.")

    st.divider()
    st.subheader("Математична модель переходу (ADC)")
    st.write("Процес перетворення аналогового сигналу в цифровий (АЦП) складається з трьох етапів:")
    st.markdown("""
    1.  Дискретизація (Sampling): Перехід від неперервного часу t до дискретних відліків n.
    2.  Квантування (Quantization): Округлення миттєвих значень амплітуди до найближчого дозволеного рівня.
    3.  Кодування (Coding): Перетворення номера рівня у двійковий код (біти).
    """)

# --- ВКЛАДКА 1: ДИСКРЕТИЗАЦІЯ ---
with tab1:
    st.header("1. Дискретизація")
    
    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Математика дискретизації", expanded=True):
        st.write("""
        **Дискретизація** — це процес заміни неперервного сигналу x(t) послідовністю його значень (відліків) у фіксовані моменти часу.
        """)
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Математична модель:**")
            st.write("Дискретизацію описують як добуток вхідного сигналу x(t) та періодичної послідовності дельта-функцій Дірака s(t):")
            st.latex(r"x_s(t) = x(t) \cdot \sum_{n=-\infty}^{\infty} \delta(t - n T_s)")
            st.write("Де T_s — період дискретизації.")
            
        with c2:
            st.markdown("**Теорема Котельникова:**")
            st.write("""
            Для відновлення сигналу без втрат частота дискретизації f_s повинна бути 
            як мінімум удвічі вищою за максимальну частоту спектру сигналу f_max.
            """)
            st.latex(r"f_s \ge 2 \cdot f_{max}")

    st.divider()
    st.subheader("Моделювання")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown("**Параметри моделі:**")
        freq_signal = st.slider("Частота сигналу f_signal (Гц)", 1, 20, 5, key="t1_freq")
        freq_sample = st.slider("Частота дискретизації f_s (Гц)", 1, 100, 15, key="t1_sample")
        
        st.write("---")
        st.write("Період вибірки:")
        st.latex(r"T_s = \frac{1}{f_s} = " + f"{1/freq_sample:.4f} " + r"\text{ c}")
        
        nyquist_lim = 2 * freq_signal
        st.metric("Межа Найквіста", f"{nyquist_lim} Гц")
        
        if freq_sample < nyquist_lim:
            st.error("Помилка: Аліасинг. Частота вибірки недостатня для відновлення сигналу.")
        else:
            st.success("Умова виконується. Відновлення коректне.")

    with col2:
        t = np.linspace(0, 1, 1000)
        analog_signal = np.sin(2 * np.pi * freq_signal * t)
        
        t_sample = np.linspace(0, 1, freq_sample)
        digital_samples = np.sin(2 * np.pi * freq_signal * t_sample)
        
        reconstructed_signal = np.interp(t, t_sample, digital_samples)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=t, y=analog_signal, mode='lines', name='x(t) - Вхідний сигнал', line=dict(color='gray', dash='dot')))
        fig.add_trace(go.Scatter(x=t, y=reconstructed_signal, mode='lines', name="x'(t) - Спроба відновлення", line=dict(color='orange', width=2)))
        fig.add_trace(go.Scatter(x=t_sample, y=digital_samples, mode='markers', name='x[n] - Дискретні точки', marker=dict(color='red', size=8)))
        
        fig.update_layout(title="Часова область", xaxis_title="Час (с)", yaxis_title="Амплітуда", margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig, use_container_width=True)

# --- ВКЛАДКА 2: КВАНТУВАННЯ ---
with tab2:
    st.header("2. Квантування")

    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Похибка квантування та SQNR", expanded=True):
        st.write("""
        **Квантування** — відображення безперервної множини значень амплітуди у скінченну дискретну множину рівнів.
        Операція є нелінійною та вносить незворотні спотворення (шум квантування).
        """)
        
        q_c1, q_c2 = st.columns(2)
        with q_c1:
            st.markdown("**Крок квантування (Delta):**")
            st.write("Залежить від динамічного діапазону V_pp та розрядності N.")
            st.latex(r"\Delta = \frac{V_{max} - V_{min}}{2^N}")
            
        with q_c2:
            st.markdown("**Співвідношення Сигнал/Шум (SQNR):**")
            st.write("Визначає теоретичну межу якості АЦП.")
            st.latex(r"SQNR_{dB} \approx 6.02 \cdot N + 1.76")

    st.divider()
    st.subheader("Моделювання")

    col_q1, col_q2 = st.columns([1, 2])
    with col_q1:
        st.markdown("**Налаштування АЦП:**")
        bit_depth = st.select_slider("Розрядність N (біт)", options=[2, 3, 4, 8, 16], value=3)
        v_range = 2.0
        
        levels = 2 ** bit_depth
        step_size = v_range / levels
        
        st.write("---")
        st.write(f"Кількість рівнів (L): **{levels}**")
        st.write(f"Крок квантування (Delta): **{step_size:.4f} В**")
        
        sqnr = 6.02 * bit_depth + 1.76
        st.info(f"Теоретичний SQNR: **{sqnr:.2f} dB**")

    with col_q2:
        t = np.linspace(0, 1, 1000)
        original = np.sin(2 * np.pi * 1 * t)
        
        signal_norm = (original + 1) / 2
        quantized_int = np.round(signal_norm * (levels - 1))
        quantized_norm = quantized_int / (levels - 1)
        quantized_signal = quantized_norm * 2 - 1
        
        error = original - quantized_signal

        fig_q = go.Figure()
        fig_q.add_trace(go.Scatter(x=t, y=original, mode='lines', name='Вхідний сигнал x(t)', line=dict(color='green', width=1)))
        fig_q.add_trace(go.Scatter(x=t, y=quantized_signal, mode='lines', name='Квантований сигнал x_q(n)', line=dict(color='blue', shape='hv')))
        fig_q.add_trace(go.Scatter(x=t, y=error, mode='lines', name='Шум квантування e(t)', line=dict(color='red', width=1), visible='legendonly'))
        
        fig_q.update_layout(title="Передавальна характеристика АЦП", xaxis_title="Час", yaxis_title="Напруга (В)", margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_q, use_container_width=True)

# --- ВКЛАДКА 3: ІНТЕРФЕЙСИ ---
with tab3:
    st.header("3. Фізичний рівень: Аналог vs Цифра")
    
    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Вплив фізичного середовища", expanded=True):
        st.write("""
        Лінія передачі характеризується наявністю шумів та спотворень. 
        Основна відмінність між інтерфейсами полягає у методі інтерпретації отриманого сигналу.
        """)
        
        col_t3_1, col_t3_2 = st.columns(2)
        with col_t3_1:
            st.markdown("**Аналоговий інтерфейс (VGA):**")
            st.latex(r"I_{pixel} \propto V(t)")
            st.write("Відсутня корекція помилок. Шум безпосередньо впливає на яскравість/колір.")
            
        with col_t3_2:
            st.markdown("**Цифровий інтерфейс (HDMI):**")
            st.latex(r"Bit = (V(t) > V_{threshold})")
            st.write("Використовується компаратор. Сигнал регенерується, шум відсікається пороговим значенням.")

    st.divider()
    st.subheader("Моделювання")

    col_setup, col_viz = st.columns([1, 2])
    with col_setup:
        st.markdown("**Параметри каналу:**")
        noise_level = st.slider("Амплітуда шуму Sigma (В)", 0.0, 0.4, 0.05)
        phase_shift = st.slider("Зсув фази (Jitter/Skew)", -0.5, 0.5, 0.25)

    with col_viz:
        pixels = np.array([0, 1, 0, 1, 0, 1, 1, 0, 0, 1]) 
        pixel_count = len(pixels)
        t_high_res = np.linspace(0, pixel_count, 800)
        
        analog_wave = np.interp(t_high_res, np.arange(pixel_count), pixels)
        noise = np.random.normal(0, noise_level, len(t_high_res))
        noisy_signal = analog_wave + noise
        
        sample_indices = np.arange(pixel_count) + 0.5 + phase_shift
        sample_indices = np.clip(sample_indices, 0, pixel_count - 0.01)
        read_voltages = np.interp(sample_indices, t_high_res, noisy_signal)
        
        fig_cable = go.Figure()
        fig_cable.add_trace(go.Scatter(x=np.arange(pixel_count), y=pixels, mode='lines', name='Логічні дані', line=dict(color='gray', dash='dot', shape='hv')))
        fig_cable.add_trace(go.Scatter(x=t_high_res, y=noisy_signal, mode='lines', name='Напруга в кабелі V(t)', line=dict(color='green', width=1.5)))
        fig_cable.update_layout(title="Сигнал у лінії передачі", yaxis_title="Напруга (В)", height=300, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_cable, use_container_width=True)
        
        fig_res = go.Figure()
        fig_res.add_trace(go.Scatter(x=sample_indices, y=read_voltages, mode='markers', name='Виміряне значення', marker=dict(color='red', size=10, symbol='circle-open', line=dict(width=2))))
        fig_res.add_hline(y=0.5, line_dash="dash", line_color="blue", annotation_text="Поріг (0.5В)")
        
        hdmi_output = (read_voltages > 0.5).astype(int)
        fig_res.add_trace(go.Bar(x=sample_indices, y=hdmi_output, name='Результат HDMI', marker_color='rgba(0,0,255,0.3)'))
        fig_res.update_layout(title="Декодування сигналу", yaxis_title="Логічний рівень", height=300, margin=dict(l=0, r=0, t=30, b=0), yaxis_range=[-0.2, 1.2])
        st.plotly_chart(fig_res, use_container_width=True)

# --- ВКЛАДКА 4: АУДІО ---
with tab4:
    st.header("4. Аудіо: Імпульсно-кодова модуляція")
    
    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Частотний діапазон та пропускна здатність", expanded=True):
        st.write("""
        **PCM (Pulse Code Modulation)** — метод цифрового представлення аналогового сигналу.
        Основні характеристики якості визначаються теоремою Котельникова та динамічним діапазоном.
        """)
        
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            st.markdown("**Чому неможливо використовувати 1000-2000 Гц?**")
            st.write("""
            Спектр людської мови сягає 4 кГц, а музики — 20 кГц.
            Згідно з теоремою Котельникова, максимальна частота, яку можна записати:
            """)
            st.latex(r"f_{max} = \frac{f_s}{2}")
            st.write("""
            При $f_s = 2000$ Гц, $f_{max} = 1000$ Гц. Цього недостатньо навіть для розбірливості мови. 
            Всі частоти вище 1000 Гц будуть втрачені або перетворяться на аліасинг-шум.
            Стандарт CD використовує 44100 Гц для покриття всього діапазону слуху (20 кГц).
            """)
            
        with col_a2:
            st.markdown("**Бітрейт (Bitrate):**")
            st.write("Інформаційна швидкість потоку:")
            st.latex(r"Bitrate = f_s \cdot N \cdot Channels")

    st.divider()
    st.subheader("Моделювання")

    c_s1, c_s2 = st.columns([1, 2])
    with c_s1:
        st.markdown("**Параметри кодування:**")
        sample_rate_audio = st.select_slider("Частота дискретизації f_s (Гц)", options=[4000, 8000, 22050, 44100], value=44100)
        bit_depth_audio = st.select_slider("Бітність N (біт)", options=[2,4, 8, 16], value=16)
        
        bitrate = sample_rate_audio * bit_depth_audio
        st.write("---")
        st.write(f"Потік даних: **{bitrate/1000:.1f} кбіт/с**")
        st.write(f"Смуга частот (Bandwidth): **{sample_rate_audio/2:.0f} Гц**")

    with c_s2:
        audio_freq = 440 # Нота Ля
        duration = 2.0
        t_audio = np.linspace(0, duration, int(sample_rate_audio * duration), endpoint=False)
        
        # Генерація
        wave_audio = 0.5 * np.sin(2 * np.pi * audio_freq * t_audio)
        
        # Симуляція зниження бітності
        levels_audio = 2 ** bit_depth_audio
        wave_quantized = np.round((wave_audio + 0.5) * (levels_audio - 1)) / (levels_audio - 1)
        wave_quantized = (wave_quantized - 0.5) * 2
        
        # Відтворення
        virtual_file = io.BytesIO()
        wav_data = (wave_quantized * 32767).astype(np.int16)
        wav.write(virtual_file, sample_rate_audio, wav_data)
        st.audio(virtual_file, format='audio/wav')
        
        # Візуалізація
        slice_view = int(sample_rate_audio * 0.01) # 10 ms
        fig_audio = go.Figure()
        fig_audio.add_trace(go.Scatter(x=t_audio[:slice_view], y=wave_quantized[:slice_view], mode='lines+markers', name='PCM Waveform'))
        fig_audio.update_layout(title="Осцилограма (фрагмент 10 мс)", xaxis_title="Час", yaxis_title="Амплітуда", margin=dict(l=0, r=0, t=30, b=0), height=300)
        st.plotly_chart(fig_audio, use_container_width=True)

# --- ВКЛАДКА 5: МОДУЛЯЦІЯ ---
with tab5:
    st.header("5. Цифрова модуляція (Modulation)")

    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Принципи маніпуляції", expanded=True):
        st.write("""
        **Маніпуляція (Keying)** — процес зміни параметрів несучого коливання відповідно до інформаційної послідовності бітів.
        """)
        
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown("**Амплітудна маніпуляція (ASK):**")
            st.latex(r"s(t) = A_i \cos(\omega_c t)")
            st.write("Кодування здійснюється зміною амплітуди.")

        with col_m2:
            st.markdown("**Частотна маніпуляція (FSK):**")
            st.latex(r"s(t) = A \cos(\omega_i t)")
            st.write("Кодування здійснюється зміною частоти.")

    st.divider()
    st.subheader("Моделювання")

    c_mod1, c_mod2 = st.columns([1, 2])
    with c_mod1:
        data_input = st.text_input("Вхідна послідовність", "10110")
        mod_type = st.radio("Метод модуляції", ["ASK (Амплітудна)", "FSK (Частотна)"])
        
        bits = [int(b) for b in data_input if b in '01']
        if not bits: bits = [1, 0, 1]

    with c_mod2:
        samples_per_bit = 100
        f_carrier = 5
        
        bit_stream_graph = np.repeat(bits, samples_per_bit)
        t_mod = np.linspace(0, len(bits), len(bit_stream_graph))
        
        if mod_type == "ASK (Амплітудна)":
            carrier = np.sin(2 * np.pi * f_carrier * t_mod)
            modulated_signal = carrier * bit_stream_graph
        elif mod_type == "FSK (Частотна)":
            freqs = np.where(bit_stream_graph == 1, f_carrier * 2.5, f_carrier)
            phase = np.cumsum(freqs) * (t_mod[1] - t_mod[0]) * 2 * np.pi
            modulated_signal = np.sin(phase)

        fig_mod = go.Figure()
        fig_mod.add_trace(go.Scatter(x=t_mod, y=bit_stream_graph, mode='lines', name='Дані (Baseband)', line=dict(color='black', width=2), yaxis='y2'))
        fig_mod.add_trace(go.Scatter(x=t_mod, y=modulated_signal, mode='lines', name='Сигнал (Passband)', line=dict(color='blue', width=1)))

        fig_mod.update_layout(
            title=f"Осцилограма: {mod_type}",
            yaxis=dict(title="Амплітуда", range=[-1.5, 1.5]),
            yaxis2=dict(title="Логічний рівень", overlaying='y', side='right', showgrid=False, range=[-0.5, 1.5]),
            margin=dict(l=0, r=0, t=30, b=0),
            height=400
        )
        st.plotly_chart(fig_mod, use_container_width=True)
        # --- ВКЛАДКА 6: ЦИФРОВА ФІЛЬТРАЦІЯ (НОВА) ---
with tab6:
    st.header("6. Цифрова фільтрація: Ковзне середнє (Moving Average)")
    
    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Лінійні цифрові фільтри", expanded=True):
        st.write("""
        **Цифровий фільтр** — це математичний алгоритм, що перетворює послідовність чисел (вхідний сигнал) в іншу послідовність (вихідний сигнал) з метою зміни частотних характеристик.
        Найпростішим типом FIR-фільтра (Finite Impulse Response) є фільтр ковзного середнього.
        """)
        
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            st.markdown("**Різницеве рівняння:**")
            st.write("Кожне значення вихідного сигналу є середнім арифметичним M останніх точок вхідного сигналу:")
            st.latex(r"y[n] = \frac{1}{M} \sum_{k=0}^{M-1} x[n-k]")
            st.write("Де $M$ — порядок фільтра (розмір вікна).")
            
        with col_f2:
            st.markdown("**Фізичний зміст:**")
            st.write("""
            Операція усереднення діє як фільтр низьких частот (Low-pass filter). 
            Вона пригнічує швидкі зміни сигналу (високочастотний шум), залишаючи повільні зміни (корисний сигнал).
            """)

    st.divider()
    st.subheader("Моделювання шумозаглушення")
    
    col_filter_ctrl, col_filter_viz = st.columns([1, 2])
    
    with col_filter_ctrl:
        st.markdown("**Параметри фільтра:**")
        window_size = st.slider("Розмір вікна M (точок)", 1, 50, 10)
        noise_amp = st.slider("Амплітуда шуму", 0.0, 1.0, 0.3)
        
        st.write("---")
        st.info("""
        Збільшення параметра M покращує придушення шуму, 
        але призводить до втрати деталізації (згладжування різких фронтів) 
        та вносить часову затримку.
        """)

    with col_filter_viz:
        # Генерація сигналу
        t_f = np.linspace(0, 4*np.pi, 200)
        clean_signal = np.sin(t_f)
        # Додавання шуму
        noise_f = np.random.normal(0, noise_amp, len(t_f))
        noisy_signal = clean_signal + noise_f
        
        # Застосування фільтра (Математична операція згортки з ядром з одиниць)
        # Ядро фільтра: [1/M, 1/M, ..., 1/M]
        kernel = np.ones(window_size) / window_size
        filtered_signal = np.convolve(noisy_signal, kernel, mode='same')
        
        fig_filt = go.Figure()
        fig_filt.add_trace(go.Scatter(x=t_f, y=noisy_signal, mode='lines', name='Зашумлений вхід x[n]', line=dict(color='lightgray', width=1)))
        fig_filt.add_trace(go.Scatter(x=t_f, y=clean_signal, mode='lines', name='Ідеал (для порівняння)', line=dict(color='green', dash='dot', width=2)))
        fig_filt.add_trace(go.Scatter(x=t_f, y=filtered_signal, mode='lines', name='Відфільтрований вихід y[n]', line=dict(color='blue', width=3)))
        
        fig_filt.update_layout(title="Результат фільтрації", xaxis_title="n (відліки)", yaxis_title="Амплітуда", height=400, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_filt, use_container_width=True)

# --- ВКЛАДКА 7: ЗГОРТКА (НОВА) ---
with tab7:
    st.header("7. Математична згортка (Convolution)")
    
    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Основа лінійних систем", expanded=True):
        st.write("""
        **Згортка** — це фундаментальна операція, що визначає вихід лінійної системи $y[n]$ як реакцію вхідного сигналу $x[n]$ на імпульсну характеристику системи $h[n]$.
        Це математична основа всієї цифрової обробки сигналів (фільтрація, ефекти відлуння, розмиття зображень).
        """)
        st.latex(r"(x * h)[n] = \sum_{k=-\infty}^{\infty} x[k] \cdot h[n-k]")
        st.write("Алгоритм: відобразити $h$ дзеркально, зсунути на $n$, перемножити з $x$ та знайти суму.")

    st.divider()
    st.subheader("Візуалізація процесу 'Зсув -> Множення -> Сума'")
    
    col_conv_ctrl, col_conv_viz = st.columns([1, 2])
    
    with col_conv_ctrl:
        st.markdown("**Керування:**")
        # Сигнал - прямокутний імпульс
        sig_len = 20
        signal_x = np.zeros(50)
        signal_x[10:10+sig_len] = 1
        
        # Ядро (Kernel) - експоненційне затухання
        kernel_len = 10
        kernel_h = np.exp(-np.linspace(0, 2, kernel_len))
        
        # Слайдер зсуву
        shift_n = st.slider("Параметр зсуву n (Час)", 0, 49, 0)
        
        st.write("---")
        st.write("**Легенда:**")
        st.write("🔵 **Синій:** Вхідний сигнал $x[k]$")
        st.write("🟠 **Помаранчевий:** Імпульсна характеристика $h[n-k]$ (рухоме вікно)")
        st.write("🔴 **Червона точка:** Результат згортки $y[n]$ у поточний момент.")

    with col_conv_viz:
        # Візуалізація зміщення ядра
        # Створюємо масив h[n-k]. Це h, розвернутий і зсунутий на n.
        # Для візуалізації просто розмістимо його у відповідній позиції на осі.
        h_shifted = np.zeros(50)
        
        # Математика індексів для відображення "наїжджання"
        start_idx = shift_n - kernel_len + 1
        end_idx = shift_n + 1
        
        # Обрізаємо межі, щоб не вийти за межі масиву
        h_indices = np.arange(start_idx, end_idx)
        valid_mask = (h_indices >= 0) & (h_indices < 50)
        
        # Заповнюємо зсунуте ядро (розвернуте у часі для формули, але тут ми показуємо вікно)
        # Для наочності показуємо саме вікно фільтра, яке рухається по сигналу
        if np.any(valid_mask):
             # Kernel flip is inherent in convolution definition usually viewed as sliding window
             h_shifted[h_indices[valid_mask]] = kernel_h[::-1][valid_mask]

        # Обчислення добутку (перетин площ)
        product = signal_x * h_shifted
        current_sum = np.sum(product)
        
        # Повна згортка для нижнього графіка
        full_convolution = np.convolve(signal_x, kernel_h, mode='full')[:50]
        
        # Графік 1: Процес перекриття
        fig_conv1 = go.Figure()
        fig_conv1.add_trace(go.Bar(y=signal_x, name='Сигнал x[k]', marker_color='rgba(0,0,255,0.3)'))
        fig_conv1.add_trace(go.Scatter(y=h_shifted, mode='lines', fill='tozeroy', name='Ядро h[n-k]', line=dict(color='orange')))
        fig_conv1.add_trace(go.Bar(y=product, name='Добуток', marker_color='rgba(255,0,0,0.5)'))
        fig_conv1.update_layout(title=f"Крок 1: Множення (n={shift_n})", yaxis_range=[0, 1.2], height=250, margin=dict(l=0, r=0, t=30, b=0), showlegend=False)
        st.plotly_chart(fig_conv1, use_container_width=True)
        
        # Графік 2: Результат (Накопичення суми)
        fig_conv2 = go.Figure()
        fig_conv2.add_trace(go.Scatter(y=full_convolution, mode='lines', name='Результат y[n]', line=dict(color='gray', dash='dot')))
        # Поточна точка
        fig_conv2.add_trace(go.Scatter(x=[shift_n], y=[full_convolution[shift_n]], mode='markers', name='Поточне значення', marker=dict(color='red', size=15)))
        
        fig_conv2.update_layout(title=f"Крок 2: Результат суми = {current_sum:.2f}", height=250, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_conv2, use_container_width=True)
        # --- ВКЛАДКА 8: СПЕКТРАЛЬНИЙ АНАЛІЗ (НОВА) ---
with tab8:
    st.header("8. Спектральний аналіз: Перетворення Фур'є")
    
    with st.expander("ТЕОРЕТИЧНІ ВІДОМОСТІ: Частотна область", expanded=True):
        st.write("""
        Будь-який складний періодичний сигнал може бути представлений як сума простих гармонічних коливань (синусоїд) з різними частотами та амплітудами.
        Перехід від часової області ($t$) до частотної ($f$) здійснюється за допомогою **Дискретного перетворення Фур'є (DFT)**.
        """)
        
        col_fft1, col_fft2 = st.columns(2)
        with col_fft1:
            st.markdown("**Формула DFT:**")
            st.latex(r"X[k] = \sum_{n=0}^{N-1} x[n] \cdot e^{-j 2\pi \frac{kn}{N}}")
            st.write("""
            Де:
            * $x[n]$ — вхідний сигнал (часові відліки).
            * $X[k]$ — комплексний спектр (амплітуда і фаза).
            * $N$ — кількість точок.
            """)
            
        with col_fft2:
            st.markdown("**Амплітудний спектр:**")
            st.write("Для візуалізації використовується модуль комплексного числа $X[k]$:")
            st.latex(r"|X[k]| = \sqrt{\text{Re}(X[k])^2 + \text{Im}(X[k])^2}")
            st.write("Він показує енергетичний внесок кожної частоти у загальний сигнал.")

    st.divider()
    st.subheader("Моделювання спектрального розкладання")
    
    col_fft_ctrl, col_fft_viz = st.columns([1, 2])
    
    with col_fft_ctrl:
        st.markdown("**Синтез сигналу:**")
        st.write("Сформуємо складний сигнал із двох синусоїд та шуму:")
        st.latex(r"x(t) = A_1 \sin(2\pi f_1 t) + A_2 \sin(2\pi f_2 t) + \text{Noise}")
        
        st.write("---")
        # Компонента 1
        f1 = st.slider("Частота f1 (Гц)", 10, 100, 50)
        a1 = st.slider("Амплітуда A1", 0.1, 2.0, 1.0)
        
        # Компонента 2
        f2 = st.slider("Частота f2 (Гц)", 10, 100, 80)
        a2 = st.slider("Амплітуда A2", 0.0, 2.0, 0.5)
        
        # Шум
        noise_power = st.slider("Рівень шуму", 0.0, 1.0, 0.2)
        
        st.markdown("**Параметри аналізу:**")
        N_points = 1000  # Кількість точок
        Fs_fft = 500     # Частота дискретизації для цього прикладу

    with col_fft_viz:
        # 1. Генерація часового сигналу
        t_fft = np.linspace(0, N_points/Fs_fft, N_points)
        
        sig1 = a1 * np.sin(2 * np.pi * f1 * t_fft)
        sig2 = a2 * np.sin(2 * np.pi * f2 * t_fft)
        noise_sig = np.random.normal(0, noise_power, N_points)
        
        composite_signal = sig1 + sig2 + noise_sig
        
        # 2. Обчислення FFT
        fft_values = np.fft.fft(composite_signal)
        fft_freqs = np.fft.fftfreq(N_points, 1/Fs_fft)
        
        # Беремо тільки позитивну частину спектру (першу половину)
        half_n = N_points // 2
        fft_freqs_pos = fft_freqs[:half_n]
        # Нормалізація амплітуди (2/N)
        fft_magnitude = 2.0/N_points * np.abs(fft_values[:half_n])
        
        # 3. Візуалізація - Часова область
        fig_time = go.Figure()
        fig_time.add_trace(go.Scatter(x=t_fft[:200], y=composite_signal[:200], mode='lines', name='x(t)', line=dict(color='black', width=1)))
        fig_time.update_layout(title="Часова область (Осцилограма)", xaxis_title="Час (с)", yaxis_title="Амплітуда", height=300, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_time, use_container_width=True)
        
        # 4. Візуалізація - Частотна область
        fig_freq = go.Figure()
        # Малюємо спектр
        fig_freq.add_trace(go.Bar(x=fft_freqs_pos, y=fft_magnitude, name='Спектр |X[k]|', marker_color='purple'))
        
        # Додаємо маркери ідеальних частот для порівняння
        fig_freq.add_vline(x=f1, line_dash="dash", line_color="green", annotation_text="f1")
        if a2 > 0:
            fig_freq.add_vline(x=f2, line_dash="dash", line_color="orange", annotation_text="f2")
            
        fig_freq.update_layout(
            title="Частотна область (Спектрограма)", 
            xaxis_title="Частота (Гц)", 
            yaxis_title="Магнітуда (Амплітуда)", 
            height=300, 
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis_range=[0, 150] # Обмежуємо вигляд для зручності
        )
        st.plotly_chart(fig_freq, use_container_width=True)

# --- ВКЛАДКА: ТЕОРЕТИЧНИЙ ДОВІДНИК ---
with tab_theory:
    st.header("Теоретичні основи цифрової обробки сигналів")
    st.markdown("""
    Цей розділ містить формалізований математичний опис процесів перетворення та обробки сигналів. 
    Матеріал структуровано за основними етапами цифрової обробки: від дискретизації до спектрального аналізу.
    """)

# --- ВКЛАДКА: ТЕОРЕТИЧНИЙ ДОВІДНИК (ПОВНА ІНТЕГРОВАНА ВЕРСІЯ) ---
with tab_theory:
    st.header("Математичний апарат цифрової обробки сигналів")
    st.markdown("""
    Цей розділ поєднує класичну теорію сигналів з поглибленим математичним аналізом та філософією сприйняття інформації.
    """)

    # --- НОВЕ: ФІЛОСОФІЯ ---
    with st.expander("0. ФІЛОСОФІЯ ЦОС: Епістемологія дискретності", expanded=False):
        st.markdown("#### Від Неперервності до Дискретності")
        st.write("""
        Світ, який ми сприймаємо (звук, світло), є **неперервним** (аналоговим). Проте обчислювальні машини оперують станами (0/1).
        ЦОС — це міст між цими світами. Це процес свідомої втрати частини інформації заради можливості обробки та зберігання решти.
        """)
        st.info("Головна дилема ЦОС: Скільки інформації можна відкинути, щоб повідомлення залишилося істинним?")
        
        st.markdown("#### Детермінізм проти Стохастики")
        st.write("""
        У класичній механіці сигнал $x(t)$ є детермінованим. У ЦОС сигнал часто розглядається як реалізація випадкового процесу,
        оскільки шум квантування та каналу є невід'ємними частинами системи.
        """)

    # --- СТАРЕ + НОВЕ: ПРОСТОРИ ---
    with st.expander("1. Теорія сигналів: Функціональний аналіз та Простори", expanded=True):
        st.markdown("#### 1.1. Простір $L^2$ (Гільбертів простір)")
        st.write("""
        У теорії сигналів енергетичні сигнали розглядаються як вектори у нескінченновимірному просторі $L^2(\\mathbb{R})$.
        Умова скінченності енергії:
        """)
        st.latex(r"E_x = \|x\|^2 = \int_{-\infty}^{\infty} |x(t)|^2 dt < \infty")
        
        st.markdown("#### 1.2. Теорема Планшереля (Збереження енергії)")
        st.write("""
        Теорема стверджує унітарність перетворення Фур'є. Енергія сигналу залишається незмінною при переході від часу до частоти:
        """)
        st.latex(r"\int_{-\infty}^{\infty} |x(t)|^2 dt = \int_{-\infty}^{\infty} |X(f)|^2 df")
        st.write("Це означає, що спектральне представлення є просто поворотом вектора сигналу в гільбертовому просторі.")

    # --- СТАРЕ: SINC ТА ВІДНОВЛЕННЯ ---
    with st.expander("2. Sinc-функція та Ідеальна інтерполяція (Reconstruction)"):
        st.markdown("#### 2.1. Властивості Sinc")
        st.write("Нормалізована функція sinc визначається як:")
        st.latex(r"\text{sinc}(t) = \frac{\sin(\pi t)}{\pi t}")
        st.write("Вона є дуальною до прямокутного вікна у частотній області: $\\text{rect}(f) \\xleftrightarrow{\\mathcal{F}} \\text{sinc}(t)$.")

        st.markdown("#### 2.2. Формула інтерполяції Віттекера-Шеннона")
        st.write("""
        Математичний опис роботи ідеального ЦАП (DAC). Відновлення неперервного сигналу $x(t)$ з відліків $x[n]$:
        """)
        st.latex(r"x(t) = \sum_{n=-\infty}^{\infty} x[n] \cdot \text{sinc}\left(\frac{t - nT_s}{T_s}\right)")
        st.write("Кожен відлік породжує 'хвилю' sinc, і їх суперпозиція формує ідеальну гладку криву.")

    # --- НОВЕ + СТАРЕ: ДИСКРЕТИЗАЦІЯ ---
    with st.expander("3. Дискретизація: Від Пуассона до Найквіста"):
        st.markdown("#### 3.1. Гребінець Дірака")
        st.write("Дискретизація — це множення сигналу на послідовність дельта-функцій:")
        st.latex(r"x_s(t) = x(t) \cdot \sum_{n=-\infty}^{\infty} \delta(t - nT_s)")
        
        st.markdown("#### 3.2. Формула підсумовування Пуассона (Aliasing)")
        st.write("Пояснює появу копій спектру. Спектр дискретизованого сигналу — це сума зсунутих копій оригінального спектру:")
        st.latex(r"X_s(f) = \frac{1}{T_s} \sum_{k=-\infty}^{\infty} X(f - k f_s)")
        
        st.markdown("#### 3.3. Критерій Найквіста")
        st.write("Щоб копії спектру не перекривалися ($X(f) \\cap X(f-f_s) = \\emptyset$), частота вибірки має бути:")
        st.latex(r"f_s > 2 \cdot f_{max}")

    # --- НОВЕ + СТАРЕ: ЛІНІЙНІ СИСТЕМИ ---
    with st.expander("4. Лінійні системи (LTI) та Згортка"):
        st.markdown("#### 4.1. Операція Згортки (Convolution)")
        st.write("Реакція системи $y[n]$ на вхідний сигнал $x[n]$ при відомій імпульсній характеристиці $h[n]$:")
        st.latex(r"y[n] = (x * h)[n] = \sum_{k=-\infty}^{\infty} x[k] h[n - k]")
        
        st.markdown("#### 4.2. Теорема про згортку")
        st.write("Складна операція згортки у часі перетворюється на просте множення у частотній області:")
        st.latex(r"x[n] * h[n] \xleftrightarrow{\mathcal{F}} X(e^{j\omega}) \cdot H(e^{j\omega})")
        
        st.markdown("#### 4.3. Власні функції (Eigenfunctions)")
        st.write("Комплексна експонента $e^{j\\omega n}$ є власною функцією LTI систем. Вона проходить через систему, змінюючи лише амплітуду та фазу, але не частоту.")

    # --- НОВЕ + СТАРЕ: КВАНТУВАННЯ ---
    with st.expander("5. Квантування: Статистична модель шуму"):
        st.write("Квантування — це нелінійна операція додавання помилки:")
        st.latex(r"x_q[n] = x[n] + e[n]")
        
        st.markdown("#### Щільність ймовірності та Потужність шуму")
        st.write("Припускаючи рівномірний розподіл помилки $e[n]$ в межах кроку $\\Delta$, дисперсія шуму становить:")
        st.latex(r"\sigma_e^2 = \int_{-\Delta/2}^{\Delta/2} e^2 \frac{1}{\Delta} de = \frac{\Delta^2}{12}")
        st.info("Це фундаментальна межа точності цифрового представлення.")

    # --- НОВЕ: СПЕКТРАЛЬНИЙ АНАЛІЗ ---
    with st.expander("6. Спектральний аналіз: Ортогональні базиси"):
        st.markdown("#### Розкладання по базису")
        st.write("DFT (Дискретне перетворення Фур'є) проектує сигнал на ортогональний базис з комплексних експонент:")
        st.latex(r"X[k] = \sum_{n=0}^{N-1} x[n] e^{-j \frac{2\pi}{N} kn}")
        
        st.markdown("#### Формула Ейлера")
        st.write("Зв'язок комплексного спектру з реальним світом:")
        st.latex(r"e^{j\phi} = \cos(\phi) + j\sin(\phi)")
        st.write("Спектр показує 'швидкість обертання' фази сигналу на комплексній площині.")

    # --- НОВЕ: МОДУЛЯЦІЯ ---
    with st.expander("7. Модуляція: Комплексна обвідна та IQ"):
        st.markdown("#### Аналітичний сигнал")
        st.write("Сучасна теорія розглядає модуляцію як зміну вектора на площині IQ (In-phase / Quadrature):")
        st.latex(r"s(t) = I(t)\cos(\omega_c t) - Q(t)\sin(\omega_c t)")
        
        st.markdown("#### Сузір'я (Constellation)")
        st.write("Інформація кодується не просто частотою чи амплітудою, а положенням точки на комплексній площині $I + jQ$.")