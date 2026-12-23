import inet.queueing.gate.PeriodicGate;
import inet.queueing.queue.PacketQueue;
import inet.queueing.server.PacketServer;
import inet.queueing.sink.PassivePacketSink;

simple FrameSource {
    gates:
        output out;
}

network Bench {
    submodules:
        src: FrameSource;
        queue: PacketQueue;
        ctrl: PeriodicGate { bitrate = 1Gbps; }
        link: PacketServer { processingTime = 0s; processingBitrate = 1Gbps; }
        sink: PassivePacketSink;
    connections:
        src.out --> queue.in;
        queue.out --> ctrl.in;
        ctrl.out --> link.in;
        link.out --> sink.in;
}
