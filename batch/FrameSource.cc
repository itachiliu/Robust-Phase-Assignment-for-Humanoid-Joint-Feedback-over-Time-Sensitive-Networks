#include <omnetpp.h>
#include "inet/common/packet/Packet.h"
#include "inet/common/packet/chunk/ByteCountChunk.h"
#include <fstream>
using namespace omnetpp;
class FrameSource : public cSimpleModule, public cListener {
    std::ifstream trace;
    std::ofstream log;
    int cycle=0;
    void initialize() override {
        trace.open("trace.txt");
        log.open("completed.txt");
        if (!trace || !log) throw cRuntimeError("Trace I/O failed");
        getParentModule()->getSubmodule("link")->subscribe("packetPushed",this);
        scheduleAt(SIMTIME_ZERO,new cMessage("load"));
    }
    void handleMessage(cMessage *tick) override {
        for(int i=0;i<24;i++){
            int release;
            if(!(trace>>release)) throw cRuntimeError("Missing release");
            auto p=new inet::Packet("feedback",inet::makeShared<inet::ByteCountChunk>(inet::B(148)));
            sendDelayed(p,SimTime(release,SIMTIME_NS),"out");
        }
        if(++cycle<512) scheduleAt(simTime()+SimTime(1,SIMTIME_MS),tick);
        else delete tick;
    }
    void receiveSignal(cComponent *,simsignal_t,cObject *,cObject *) override {
        log<<simTime().inUnit(SIMTIME_NS)<<"\n";
    }
    void finish() override {
        log.close();
        getParentModule()->getSubmodule("link")->unsubscribe("packetPushed",this);
    }
};
Define_Module(FrameSource);
