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

# Визначення вкладок
tab_intro, tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Вступ: Теорія сигналів",
    "1. Дискретизація (Час)", 
    "2. Квантування (Амплітуда)", 
    "3. Інтерфейси (Фізичний рівень)",
    "4. Аудіо (PCM)",
    "5. Модуляція (ASK/FSK)"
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