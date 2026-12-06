# -*- coding: utf-8 -*-

import wave
#from scipy import fromstring,int16
import scipy
import scipy.signal
import numpy as np
from pylab import *
import struct
import array

def fft(b, y, x, fs):
    b = list(b)
    y = list(y)
    x = list(x)

    N = 1024

    #N点以上ないとFFTできないから、
    for i in range(N):
        b.append(0.0)
        y.append(0.0)
        x.append(0.0)


    #フィルタ係数
    B = np.fft.fft(b[0:N])
    bfreqList = np.fft.fftfreq(N, d=1.0/fs)
    bspectrum = [np.sqrt(c.real ** 2 + c.imag ** 2) for c in B]

    """
    subplot(221)
    plot(range(0, N), b[0:N])
    axis([0, N, -0.3, 1.0])
    xlabel("time[sample]")
    ylabel("amplitude")

    subplot(223)
    n = len(bfreqList)/2
    plot(bfreqList[:n], bspectrum[:n], linestyle='-')
    axis([0, fs/2, 0, 1.2])
    xlabel("frequency [Hz]")
    ylabel("spectrum")
    """
    #フィルタをかけた波形
    Y = np.fft.fft(y)
    yfreqList = np.fft.fftfreq(N, d=1.0/fs)
    yspectrum = [np.sqrt(c.real ** 2 + c.imag ** 2) for c in Y]

    """
    subplot(222)
    plot(range(0, N), y[0:N])
    axis([0, N, -0.003, 0.001])
    xlabel("time[sample]")
    ylabel("amplitude")
    subplot(224)
    n = len(yfreqList)/2
    plot(yfreqList[:n], yspectrum[:n], linestyle='-')
    axis([0, fs/2, 0.0, 0.22])
    xlabel("frequency [Hz]")
    ylabel("spectrum")
    show()
    """
    return Y


def filter(x, G, fs):

    nyq = fs / 2.0		#ナイキスト

	#IFFT
#	A = list()
#	for i in range(0,1023):
#		A.append(G[int(i*(30000.0/1024))])
    g = list()
    g = np.fft.ifft(G)

    b = list()
    for i in range(512):
        b.append(g[512-i])
    for i in range(512):
        b.append(g[i])

    N = 1024
    hanwin = np.hanning(N+1)
    for i in range(len(b)):
        b[i] *= hanwin[i]  
    
    y = scipy.signal.lfilter(b,1,x)
    Y = fft(b,y,x,fs)

    return y,Y


def input(G):
    for i in range(0,15000):
        #約15000Hzで-70dBになるから
        if i<=125:
            G.append(0.0)
        elif i<=500:
            G.append(-i/75.0 +5.0/3.0)
        elif i<=1000:
            G.append(-5.0)
        elif i<=1500:
            G.append(-i/125.0 +3.0)
        elif i<=2200:
            G.append(-i/70.0 +87.0/7.0)
        else:	G.append(-i*23.0/5800.0 -298.0/29.0)

    for i in range(0,15000):
        G[i] = 10.0**(G[i]/20.0)
    for i in range(0,15000):
        G.append(G[14999-i])

def save(data, fs, bit, channel, filename):
    wf = wave.open(filename, "wb")
    wf.setnchannels(channel)
    wf.setsampwidth(bit//8)
    wf.setframerate(fs)
    wf.writeframes(array.array('h', data).tobytes())
    wf.close()

def view(X, Y, fs):
    N = 1024    
#    x = list(x)
#    y = list(y)
#    for i in range(N):
#        x.append(0.0)
#        y.append(0.0)

#    d = 1.0/fs
    
#    X = np.fft.fft(x[0:N])
#    xfreqList = scipy.fftpack.fftfreq(N, d)
#	xspectrum = [np.sqrt(c.real ** 2 + c.imag ** 2) for c in X]
    xad = np.abs(X)
    xfreq = np.linspace(0,fs,len(xad))
#	xspec = list()
#	for i in range(len(xad)):
#		xspec.append(xad[i] ** 2)


    subplot(211)
    n = len(xfreq)//2
    plot(xfreq, 20*log10(xad))
    axis([0, fs/2, -60, 60])
#    xlim(0,fs/2)
    xlabel("frequency [Hz]")
    ylabel("spectrum")

#    Y = np.fft.fft(y[0:N])
#    yfreqList = np.fft.fftfreq(N, d=1.0/fs)
#	yspectrum = [np.sqrt(c.real ** 2 + c.imag ** 2) for c in Y]
    yad = np.abs(Y)
    yfreq = np.linspace(0, fs, len(yad))
#	yspec = list()
#	for i in range(len(yad)):
#		yspec.append(yad[i] ** 2)

    subplot(212)
    n = len(yfreq)//2
    plot(yfreq, 20*log10(yad))
    axis([0, fs/2, -60, 60])
#    xlim(0,fs/2)
    xlabel("frequency [Hz]")
    ylabel("spectrum")
    show()

if __name__ == '__main__':
    rf = wave.open("[]boy.wav","rb")
    fs = rf.getframerate()
    chan = rf.getnchannels()
    xs = rf.readframes(rf.getnframes())
    xa = frombuffer(xs,dtype="int16")
    x = xa / 32768.0	#[-1,1]に正規化
    rf.close()

#	b = scipy.signal.firwin(numtaps, [fe1,fe2], pass_zero=False)	#LPF
    G = list()	#周波数特性を入力
    input(G)
    y, Y = filter(x, G, fs)#フィルタをかける

    """
##周波数特性の表示
	plot(G)
	axis([0,30000,0.0,1.0])
	xlabel("sample")
	ylabel("spectrum")
	show()
    """
    X = np.fft.fft(x)
    Y = np.fft.fft(y)
    """
	N = 25000
	subplot(211)
	plot(np.abs(X[0:N]))
	axis([0,25000,0,700])

	subplot(212)
	plot(np.abs(Y[0:N]))
	axis([0,25000,0,700])
	show()
    """
    print(len(X),len(Y))
    y = [int16(v * 32767) for v in y]
    view(X, Y, fs)
    #y = struct.pack("h" * len(y), *y)
    #for i in range(len(y)):
    #    y[i] = struct.pack("h", y[i])
    save(y, fs, 16, chan, "[f]boy.wav")
