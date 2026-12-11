#!/usr/bin/env python3
"""Generator for the backportctl card (ranked-git-history-rehearsal).

Builds Tamar's `backport/` folder with REAL git: a small out-of-tree C driver (ksusb, the fictional Kestrel KS-U3 USB
device controller; own code written for this card) with an upstream history, two diverged vendor branches
(bsp-5.15 forked at v2.3, bsp-5.10 forked at v2.2), the v2 patch series as a mailing-list thread mbox (mboxrd, made
from `git format-patch --stdout`), git bundles of the vendor repo and of upstream, and her hand resolution for patch 5.
Every author/committer name and date is fixed, so commit, tree and blob ids are the same on every run.

Truth (truth/truth.json) is computed here by reference implementations of the rules Tamar states in the idea file,
using the same git binary: rehearsal statuses (clean / 3-way / fail), hunk dependencies (blame on upstream), missing
base ranges, minimal pick sets, conflict origins, resolution and replay trees.

Run from the assets folder:  python3 -I gen/build.py      (needs git >= 2.40 on PATH; ~5 s)
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent          # assets/<id>/
SAMPLES = HERE / "samples" / "backport"
CHECK = HERE / "check_inputs"
TRUTH = HERE / "truth"


def k(text):
    """C is written here with 4-space indents; the files use kernel tabs (8 columns). Block indents become tabs;
    continuation lines (inside an open parenthesis and indented past it) keep their visual alignment under the
    opening line, re-expressed as tabs + spaces at 8 columns."""
    out, stack = [], []          # stack of (source indent, tabs) of the line that opened each '('
    for line in text.split("\n"):
        n = len(line) - len(line.lstrip(" "))
        body = line[n:]
        if stack and (n % 4 or n > stack[-1][0] + 4):
            col = n + 4 * stack[-1][1]
            tabs, sp = divmod(col, 8)
        else:
            tabs, sp = divmod(n, 4)
        out.append("\t" * tabs + " " * sp + body)
        q = None
        for i, ch in enumerate(body):
            if q:
                if ch == q and body[i - 1] != "\\":
                    q = None
            elif ch in "\"'":
                q = ch
            elif ch == "(":
                stack.append((n, tabs))
            elif ch == ")" and stack:
                stack.pop()
    return "\n".join(out)


# ----------------------------------------------------------------------------------------------------------------
# ksusb at v2.3 (upstream), own code. Earlier tags are made by reversing the pre-2.3 edits below.
# ----------------------------------------------------------------------------------------------------------------
V23 = {}

V23["README.md"] = """# ksusb

Out-of-tree Linux driver for the USB 3.2 Gen 1 device controller in the Kestrel KS-U3 SoC family.

Build against a configured kernel tree:

    make -C /path/to/linux M=$PWD/drivers/ksusb modules

Patches go to the ksusb list (ksusb@lists.kestrelsi.org), one series per topic, generated with
`git format-patch --cover-letter` and sent with `git send-email`. Base your series on `main`.

Maintainer: Søren Kjærgaard <soren.kjaergaard@kestrelsi.com>
"""

V23["drivers/ksusb/Kconfig"] = k("""# SPDX-License-Identifier: GPL-2.0-only
config USB_KSUSB
    tristate "Kestrel KS-U3 USB device controller"
    depends on USB_GADGET
    help
      Say Y or M here if your board uses the USB device controller in a
      Kestrel KS-U3 SoC. The module will be called ksusb.
""")

V23["drivers/ksusb/Makefile"] = """# SPDX-License-Identifier: GPL-2.0-only
obj-$(CONFIG_USB_KSUSB)	+= ksusb.o
ksusb-y			:= core.o ep0.o gadget.o debugfs.o
CFLAGS_core.o		:= -I$(src)
"""

V23["drivers/ksusb/core.h"] = k("""/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * core.h - Kestrel KS-U3 USB device controller driver
 *
 * Copyright (C) 2023-2025 Kestrel Silicon Oy
 */

#ifndef __KSUSB_CORE_H
#define __KSUSB_CORE_H

#include <linux/device.h>
#include <linux/spinlock.h>
#include <linux/usb/ch9.h>
#include <linux/usb/gadget.h>

#define KSUSB_NUM_EPS           16
#define KSUSB_EP0_BUF_SIZE      512

/* Global registers */
#define KSUSB_GCTL              0x0000
#define KSUSB_GSTS              0x0004
#define KSUSB_GUID              0x0008
#define KSUSB_GEVNT             0x000c
#define KSUSB_DCTL              0x0100
#define KSUSB_DSTS              0x0104
#define KSUSB_DEVTEN            0x0108
#define KSUSB_DEPCMD(n)         (0x0200 + (n) * 0x10)
#define KSUSB_DEPSTS(n)         (0x0204 + (n) * 0x10)

/* GCTL bits */
#define KSUSB_GCTL_CORESOFTRESET        BIT(0)
#define KSUSB_GCTL_RUN                  BIT(1)
#define KSUSB_GCTL_U1U2_EN              BIT(4)

/* DSTS bits */
#define KSUSB_DSTS_LINK_MASK            GENMASK(21, 18)
#define KSUSB_DSTS_LINK(r)              (((r) & KSUSB_DSTS_LINK_MASK) >> 18)
#define KSUSB_DSTS_SPEED_MASK           GENMASK(2, 0)

/* DEPCMD */
#define KSUSB_DEPCMD_ACTIVE             BIT(10)
#define KSUSB_DEPCMD_STALL              0x04
#define KSUSB_DEPCMD_CLEARSTALL         0x05
#define KSUSB_DEPCMD_START              0x06
#define KSUSB_DEPCMD_STOP               0x08

enum ksusb_ep0_state {
    EP0_IDLE,
    EP0_SETUP,
    EP0_DATA,
    EP0_STATUS,
};

struct ksusb;
struct ksusb_ep;

struct ksusb_request {
    struct usb_request      req;
    struct list_head        list;
    struct ksusb_ep         *dep;
    unsigned int            pending:1;
    unsigned int            mapped:1;
};

struct ksusb_ep {
    struct usb_ep           ep;
    struct ksusb            *ks;
    struct list_head        queue;
    u8                      number;
    u8                      type;
    unsigned int            enabled:1;
    unsigned int            stalled:1;
    unsigned int            busy:1;
    char                    name[12];
};

struct ksusb_ep0_ctx {
    enum ksusb_ep0_state    state;
    struct usb_ctrlrequest  setup;
    void                    *buf;
    dma_addr_t              buf_dma;
    bool                    three_stage;
    bool                    dir_in;
};

struct ksusb {
    struct device           *dev;
    void __iomem            *regs;
    spinlock_t              lock;
    int                     irq;

    struct usb_gadget       gadget;
    struct usb_gadget_driver *driver;
    struct ksusb_ep         eps[KSUSB_NUM_EPS];
    struct ksusb_ep0_ctx    ep0;

    struct dentry           *debug_root;
    u32                     revision;
    unsigned int            connected:1;
    unsigned int            softconnect:1;
};

static inline u32 ksusb_readl(struct ksusb *ks, u32 offset)
{
    return readl(ks->regs + offset);
}

static inline void ksusb_writel(struct ksusb *ks, u32 offset, u32 value)
{
    writel(value, ks->regs + offset);
}

int ksusb_core_soft_reset(struct ksusb *ks);
int ksusb_gadget_init(struct ksusb *ks);
void ksusb_gadget_exit(struct ksusb *ks);
void ksusb_ep0_interrupt(struct ksusb *ks, u32 event);
int ksusb_ep0_queue(struct ksusb_ep *dep, struct ksusb_request *req);
int ksusb_send_ep_cmd(struct ksusb_ep *dep, u32 cmd, u32 param);
void ksusb_gadget_giveback(struct ksusb_ep *dep, struct ksusb_request *req,
                           int status);
void ksusb_disconnect_gadget(struct ksusb *ks);
void ksusb_debugfs_init(struct ksusb *ks);

#endif /* __KSUSB_CORE_H */
""")

V23["drivers/ksusb/core.c"] = k("""// SPDX-License-Identifier: GPL-2.0-only
/*
 * core.c - Kestrel KS-U3 USB device controller core
 *
 * Copyright (C) 2023-2025 Kestrel Silicon Oy
 */

#include <linux/clk.h>
#include <linux/delay.h>
#include <linux/dma-mapping.h>
#include <linux/interrupt.h>
#include <linux/io.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/platform_device.h>

#include "core.h"

#define KSUSB_EVENT_EP0         BIT(0)
#define KSUSB_EVENT_DISCONNECT  BIT(1)
#define KSUSB_EVENT_RESET       BIT(2)
#define KSUSB_EVENT_CONNDONE    BIT(3)

static irqreturn_t ksusb_irq(int irq, void *data)
{
    struct ksusb *ks = data;
    u32 event;

    event = ksusb_readl(ks, KSUSB_GEVNT);
    if (!event)
        return IRQ_NONE;

    ksusb_writel(ks, KSUSB_GEVNT, event);

    spin_lock(&ks->lock);
    if (event & KSUSB_EVENT_DISCONNECT)
        ksusb_disconnect_gadget(ks);
    if (event & KSUSB_EVENT_RESET)
        usb_gadget_set_state(&ks->gadget, USB_STATE_DEFAULT);
    if (event & KSUSB_EVENT_CONNDONE)
        ks->connected = 1;
    if (event & KSUSB_EVENT_EP0)
        ksusb_ep0_interrupt(ks, event);
    spin_unlock(&ks->lock);

    return IRQ_HANDLED;
}

static void ksusb_read_revision(struct ksusb *ks)
{
    ks->revision = ksusb_readl(ks, KSUSB_GUID);
    dev_info(ks->dev, "KS-U3 device controller, IP revision %u.%02u\\n",
             ks->revision >> 8, ks->revision & 0xff);
}

#define KSUSB_SOFT_RESET_TRIES  1000

int ksusb_core_soft_reset(struct ksusb *ks)
{
    int retries = KSUSB_SOFT_RESET_TRIES;
    u32 reg;

    reg = ksusb_readl(ks, KSUSB_GCTL);
    ksusb_writel(ks, KSUSB_GCTL, reg | KSUSB_GCTL_CORESOFTRESET);

    do {
        reg = ksusb_readl(ks, KSUSB_GCTL);
        if (!(reg & KSUSB_GCTL_CORESOFTRESET))
            return 0;
        cpu_relax();
    } while (--retries);

    dev_err(ks->dev, "soft reset did not complete\\n");
    return -ETIMEDOUT;
}

static int ksusb_probe(struct platform_device *pdev)
{
    struct device *dev = &pdev->dev;
    struct ksusb *ks;
    int ret;

    ks = devm_kzalloc(dev, sizeof(*ks), GFP_KERNEL);
    if (!ks)
        return -ENOMEM;

    ks->dev = dev;
    spin_lock_init(&ks->lock);
    platform_set_drvdata(pdev, ks);

    ks->regs = devm_platform_ioremap_resource(pdev, 0);
    if (IS_ERR(ks->regs))
        return PTR_ERR(ks->regs);

    ks->irq = platform_get_irq(pdev, 0);
    if (ks->irq < 0)
        return ks->irq;

    ksusb_read_revision(ks);

    ret = ksusb_core_soft_reset(ks);
    if (ret)
        return ret;

    ret = devm_request_irq(dev, ks->irq, ksusb_irq, IRQF_SHARED,
                           dev_name(dev), ks);
    if (ret)
        return ret;

    ret = ksusb_gadget_init(ks);
    if (ret)
        return ret;

    ksusb_debugfs_init(ks);
    return 0;
}

static void ksusb_remove(struct platform_device *pdev)
{
    struct ksusb *ks = platform_get_drvdata(pdev);

    debugfs_remove_recursive(ks->debug_root);
    ksusb_gadget_exit(ks);
}

static const struct of_device_id ksusb_of_match[] = {
    { .compatible = "kestrel,ks-u3-udc" },
    { }
};
MODULE_DEVICE_TABLE(of, ksusb_of_match);

static struct platform_driver ksusb_driver = {
    .probe          = ksusb_probe,
    .remove_new     = ksusb_remove,
    .driver         = {
        .name           = "ksusb",
        .of_match_table = ksusb_of_match,
    },
};
module_platform_driver(ksusb_driver);

MODULE_DESCRIPTION("Kestrel KS-U3 USB device controller driver");
MODULE_LICENSE("GPL");
""")

V23["drivers/ksusb/ep0.c"] = k("""// SPDX-License-Identifier: GPL-2.0-only
/*
 * ep0.c - Kestrel KS-U3 control endpoint handling
 *
 * Copyright (C) 2023-2025 Kestrel Silicon Oy
 */

#include <linux/kernel.h>
#include <linux/slab.h>
#include <linux/spinlock.h>
#include <linux/usb/ch9.h>
#include <linux/usb/gadget.h>

#include "core.h"
#include "trace.h"

static int ksusb_ep0_start_trans(struct ksusb *ks, dma_addr_t dma, u32 len)
{
    struct ksusb_ep *dep = &ks->eps[0];
    int ret;

    ksusb_writel(ks, KSUSB_DEPCMD(0) + 0x8, lower_32_bits(dma));
    ksusb_writel(ks, KSUSB_DEPCMD(0) + 0xc, upper_32_bits(dma));
    ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_START, len);
    if (ret)
        dev_err(ks->dev, "ep0: start transfer failed: %d\\n", ret);

    return ret;
}

static void ksusb_ep0_prepare_setup(struct ksusb *ks)
{
    ks->ep0.state = EP0_SETUP;
    ks->ep0.three_stage = false;
    ksusb_ep0_start_trans(ks, ks->ep0.buf_dma, 8);
}

static void ksusb_ep0_stall(struct ksusb *ks)
{
    struct ksusb_ep *dep = &ks->eps[0];

    ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STALL, 0);
    dep->stalled = 1;
}

static int ksusb_ep0_get_status(struct ksusb *ks, struct usb_ctrlrequest *ctrl)
{
    __le16 *response = ks->ep0.buf;
    u16 status = 0;

    switch (ctrl->bRequestType & USB_RECIP_MASK) {
    case USB_RECIP_DEVICE:
        status = 1 << USB_DEVICE_SELF_POWERED;
        break;
    case USB_RECIP_INTERFACE:
        break;
    case USB_RECIP_ENDPOINT: {
        u8 num = le16_to_cpu(ctrl->wIndex) & USB_ENDPOINT_NUMBER_MASK;

        if (num >= KSUSB_NUM_EPS)
            return -EINVAL;
        if (ks->eps[num].stalled)
            status = 1 << USB_ENDPOINT_HALT;
        break;
    }
    default:
        return -EINVAL;
    }

    *response = cpu_to_le16(status);
    ks->ep0.dir_in = true;
    return ksusb_ep0_start_trans(ks, ks->ep0.buf_dma, sizeof(*response));
}

static int ksusb_ep0_set_address(struct ksusb *ks, struct usb_ctrlrequest *ctrl)
{
    u16 addr = le16_to_cpu(ctrl->wValue);
    u32 reg;

    if (addr > 127) {
        dev_err(ks->dev, "ep0: invalid address %u\\n", addr);
        return -EINVAL;
    }

    reg = ksusb_readl(ks, KSUSB_DCTL);
    reg &= ~GENMASK(10, 4);
    reg |= addr << 4;
    ksusb_writel(ks, KSUSB_DCTL, reg);

    usb_gadget_set_state(&ks->gadget,
                         addr ? USB_STATE_ADDRESS : USB_STATE_DEFAULT);
    return 0;
}

static int ksusb_ep0_set_sel(struct ksusb *ks, struct usb_ctrlrequest *ctrl)
{
    if (le16_to_cpu(ctrl->wLength) != 6) {
        dev_err(ks->dev, "ep0: SET_SEL with wLength %u\\n",
                le16_to_cpu(ctrl->wLength));
        return -EINVAL;
    }

    ks->ep0.dir_in = false;
    return ksusb_ep0_start_trans(ks, ks->ep0.buf_dma, 6);
}

static int ksusb_ep0_delegate(struct ksusb *ks, struct usb_ctrlrequest *ctrl)
{
    int ret;

    spin_unlock(&ks->lock);
    ret = ks->driver->setup(&ks->gadget, ctrl);
    spin_lock(&ks->lock);

    return ret;
}

/*
 * Standard requests that the controller answers on its own. Everything
 * else goes to the gadget driver. The KS-U2 needed a 2 ms delay after
 * SET_ADDRESS here; the KS-U3 latches the address in hardware.
 */
static int ksusb_ep0_std_request(struct ksusb *ks, struct usb_ctrlrequest *ctrl)
{
    switch (ctrl->bRequest) {
    case USB_REQ_GET_STATUS:
        return ksusb_ep0_get_status(ks, ctrl);
    case USB_REQ_SET_ADDRESS:
        return ksusb_ep0_set_address(ks, ctrl);
    case USB_REQ_SET_SEL:
        return ksusb_ep0_set_sel(ks, ctrl);
    default:
        return ksusb_ep0_delegate(ks, ctrl);
    }
}

static void ksusb_ep0_handle_setup(struct ksusb *ks)
{
    struct usb_ctrlrequest *ctrl = &ks->ep0.setup;
    int ret;

    memcpy(ctrl, ks->ep0.buf, sizeof(*ctrl));
    trace_ksusb_ctrl_req(ctrl);

    if (!ks->driver) {
        dev_dbg(ks->dev, "ep0: setup with no gadget driver bound\\n");
        ksusb_ep0_stall(ks);
        ksusb_ep0_prepare_setup(ks);
        return;
    }

    ks->ep0.three_stage = !!ctrl->wLength;
    ks->ep0.dir_in = !!(ctrl->bRequestType & USB_DIR_IN);

    if ((ctrl->bRequestType & USB_TYPE_MASK) == USB_TYPE_STANDARD)
        ret = ksusb_ep0_std_request(ks, ctrl);
    else
        ret = ksusb_ep0_delegate(ks, ctrl);

    if (ret < 0) {
        dev_dbg(ks->dev, "ep0: request %02x.%02x failed: %d\\n",
                ctrl->bRequestType, ctrl->bRequest, ret);
        ksusb_ep0_stall(ks);
        ksusb_ep0_prepare_setup(ks);
        return;
    }

    ks->ep0.state = ks->ep0.three_stage ? EP0_DATA : EP0_STATUS;
}

static void ksusb_ep0_complete_status(struct ksusb *ks)
{
    struct ksusb_ep *dep = &ks->eps[0];
    struct ksusb_request *req;

    if (!list_empty(&dep->queue)) {
        req = list_first_entry(&dep->queue, struct ksusb_request, list);
        ksusb_gadget_giveback(dep, req, 0);
    }

    ksusb_ep0_prepare_setup(ks);
}

void ksusb_ep0_interrupt(struct ksusb *ks, u32 event)
{
    switch (ks->ep0.state) {
    case EP0_SETUP:
        ksusb_ep0_handle_setup(ks);
        break;
    case EP0_DATA:
        ks->ep0.state = EP0_STATUS;
        break;
    case EP0_STATUS:
        ksusb_ep0_complete_status(ks);
        break;
    default:
        dev_warn(ks->dev, "ep0: event %08x in idle state\\n", event);
        break;
    }
}

int ksusb_ep0_queue(struct ksusb_ep *dep, struct ksusb_request *req)
{
    struct ksusb *ks = dep->ks;
    int ret;

    if (ks->ep0.state != EP0_DATA) {
        dev_err(ks->dev, "ep0: queue in state %d\\n", ks->ep0.state);
        ksusb_ep0_stall(ks);
        ksusb_ep0_prepare_setup(ks);
        return -EINVAL;
    }

    req->pending = 1;
    list_add_tail(&req->list, &dep->queue);

    ret = usb_gadget_map_request(&ks->gadget, &req->req, ks->ep0.dir_in);
    if (ret)
        return ret;
    req->mapped = 1;

    return ksusb_ep0_start_trans(ks, req->req.dma, req->req.length);
}
""")

V23["drivers/ksusb/gadget.c"] = k("""// SPDX-License-Identifier: GPL-2.0-only
/*
 * gadget.c - Kestrel KS-U3 gadget API glue and non-control endpoints
 *
 * Copyright (C) 2023-2025 Kestrel Silicon Oy
 */

#include <linux/delay.h>
#include <linux/dma-mapping.h>
#include <linux/list.h>
#include <linux/slab.h>
#include <linux/spinlock.h>
#include <linux/usb/gadget.h>

#include "core.h"
#include "trace.h"

#define to_ksusb_ep(e)          container_of(e, struct ksusb_ep, ep)
#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)

int ksusb_send_ep_cmd(struct ksusb_ep *dep, u32 cmd, u32 param)
{
    struct ksusb *ks = dep->ks;
    int retries = 500;
    u32 reg;

    ksusb_writel(ks, KSUSB_DEPCMD(dep->number) + 0x4, param);
    ksusb_writel(ks, KSUSB_DEPCMD(dep->number), cmd | KSUSB_DEPCMD_ACTIVE);

    do {
        reg = ksusb_readl(ks, KSUSB_DEPCMD(dep->number));
        if (!(reg & KSUSB_DEPCMD_ACTIVE))
            return 0;
        udelay(1);
    } while (--retries);

    dev_err(ks->dev, "%s: command %02x timed out\\n", dep->name, cmd);
    return -ETIMEDOUT;
}

void ksusb_gadget_giveback(struct ksusb_ep *dep, struct ksusb_request *req,
                           int status)
{
    struct ksusb *ks = dep->ks;

    list_del(&req->list);
    if (req->req.status == -EINPROGRESS)
        req->req.status = status;

    if (req->mapped) {
        usb_gadget_unmap_request(&ks->gadget, &req->req, dep->number & 1);
        req->mapped = 0;
    }
    req->pending = 0;

    trace_ksusb_giveback(req);

    spin_unlock(&ks->lock);
    usb_gadget_giveback_request(&dep->ep, &req->req);
    spin_lock(&ks->lock);
}

static int ksusb_ep_stop(struct ksusb_ep *dep)
{
    struct ksusb *ks = dep->ks;
    unsigned long timeout;
    u32 reg;
    int ret;

    ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STOP, 0);
    if (ret)
        return ret;

    timeout = jiffies + msecs_to_jiffies(100);
    do {
        reg = ksusb_readl(ks, KSUSB_DEPSTS(dep->number));
        if (!(reg & KSUSB_DEPCMD_ACTIVE))
            return 0;
        udelay(20);
    } while (time_before(jiffies, timeout));

    dev_err(ks->dev, "%s: endpoint stop timed out\\n", dep->name);
    return -ETIMEDOUT;
}

static int ksusb_gadget_ep_enable(struct usb_ep *ep,
                                  const struct usb_endpoint_descriptor *desc)
{
    struct ksusb_ep *dep = to_ksusb_ep(ep);
    struct ksusb *ks = dep->ks;
    unsigned long flags;

    if (!desc || desc->bDescriptorType != USB_DT_ENDPOINT)
        return -EINVAL;

    spin_lock_irqsave(&ks->lock, flags);
    dep->type = usb_endpoint_type(desc);
    dep->ep.maxpacket = usb_endpoint_maxp(desc);
    dep->enabled = 1;
    spin_unlock_irqrestore(&ks->lock, flags);

    dev_dbg(ks->dev, "%s: enabled, type %u maxp %u\\n", dep->name,
            dep->type, dep->ep.maxpacket);
    return 0;
}

static int ksusb_gadget_ep_disable(struct usb_ep *ep)
{
    struct ksusb_ep *dep = to_ksusb_ep(ep);
    struct ksusb *ks = dep->ks;
    struct ksusb_request *req;
    unsigned long flags;

    spin_lock_irqsave(&ks->lock, flags);
    if (dep->busy)
        ksusb_ep_stop(dep);

    while (!list_empty(&dep->queue)) {
        req = list_first_entry(&dep->queue, struct ksusb_request, list);
        ksusb_gadget_giveback(dep, req, -ESHUTDOWN);
    }

    dep->enabled = 0;
    dep->busy = 0;
    spin_unlock_irqrestore(&ks->lock, flags);
    return 0;
}

static struct usb_request *ksusb_gadget_alloc_request(struct usb_ep *ep,
                                                      gfp_t gfp_flags)
{
    struct ksusb_request *req;

    req = kzalloc(sizeof(*req), gfp_flags);
    if (!req)
        return NULL;

    req->dep = to_ksusb_ep(ep);
    INIT_LIST_HEAD(&req->list);
    return &req->req;
}

static void ksusb_gadget_free_request(struct usb_ep *ep, struct usb_request *request)
{
    kfree(to_ksusb_request(request));
}

static int ksusb_gadget_ep_queue(struct usb_ep *ep, struct usb_request *request,
                                 gfp_t gfp_flags)
{
    struct ksusb_ep *dep = to_ksusb_ep(ep);
    struct ksusb_request *req = to_ksusb_request(request);
    struct ksusb *ks = dep->ks;
    unsigned long flags;
    int ret;

    spin_lock_irqsave(&ks->lock, flags);
    request->status = -EINPROGRESS;
    request->actual = 0;
    trace_ksusb_ep_queue(req);

    if (dep->number == 0)
        ret = ksusb_ep0_queue(dep, req);
    else if (!dep->enabled)
        ret = -ESHUTDOWN;
    else {
        req->pending = 1;
        list_add_tail(&req->list, &dep->queue);
        ret = 0;
    }
    spin_unlock_irqrestore(&ks->lock, flags);

    return ret;
}

static const struct usb_ep_ops ksusb_ep_ops = {
    .enable         = ksusb_gadget_ep_enable,
    .disable        = ksusb_gadget_ep_disable,
    .alloc_request  = ksusb_gadget_alloc_request,
    .free_request   = ksusb_gadget_free_request,
    .queue          = ksusb_gadget_ep_queue,
};

void ksusb_disconnect_gadget(struct ksusb *ks)
{
    struct usb_gadget_driver *driver = ks->driver;

    ks->connected = 0;
    ks->gadget.speed = USB_SPEED_UNKNOWN;
    usb_gadget_set_state(&ks->gadget, USB_STATE_NOTATTACHED);

    if (driver && driver->disconnect) {
        spin_unlock(&ks->lock);
        driver->disconnect(&ks->gadget);
        spin_lock(&ks->lock);
    }
}

static int ksusb_gadget_pullup(struct usb_gadget *g, int is_on)
{
    struct ksusb *ks = container_of(g, struct ksusb, gadget);
    unsigned long flags;
    u32 reg;

    spin_lock_irqsave(&ks->lock, flags);
    reg = ksusb_readl(ks, KSUSB_DCTL);
    if (is_on)
        reg |= KSUSB_GCTL_RUN;
    else
        reg &= ~KSUSB_GCTL_RUN;
    ksusb_writel(ks, KSUSB_DCTL, reg);
    ks->softconnect = !!is_on;
    spin_unlock_irqrestore(&ks->lock, flags);

    return 0;
}

static const struct usb_gadget_ops ksusb_gadget_ops = {
    .pullup         = ksusb_gadget_pullup,
};

int ksusb_gadget_init(struct ksusb *ks)
{
    int i;

    ks->gadget.ops = &ksusb_gadget_ops;
    ks->gadget.max_speed = USB_SPEED_SUPER;
    ks->gadget.name = "ksusb";
    INIT_LIST_HEAD(&ks->gadget.ep_list);

    for (i = 0; i < KSUSB_NUM_EPS; i++) {
        struct ksusb_ep *dep = &ks->eps[i];

        dep->ks = ks;
        dep->number = i;
        snprintf(dep->name, sizeof(dep->name), "ep%u%s", i >> 1,
                 (i & 1) ? "in" : "out");
        dep->ep.name = dep->name;
        dep->ep.ops = &ksusb_ep_ops;
        INIT_LIST_HEAD(&dep->queue);
        if (i == 0)
            ks->gadget.ep0 = &dep->ep;
        else
            list_add_tail(&dep->ep.ep_list, &ks->gadget.ep_list);
    }

    return usb_add_gadget_udc(ks->dev, &ks->gadget);
}

void ksusb_gadget_exit(struct ksusb *ks)
{
    usb_del_gadget_udc(&ks->gadget);
}
""")

V23["drivers/ksusb/debugfs.c"] = k("""// SPDX-License-Identifier: GPL-2.0-only
/*
 * debugfs.c - Kestrel KS-U3 debugfs interface
 *
 * Copyright (C) 2023-2025 Kestrel Silicon Oy
 */

#include <linux/debugfs.h>
#include <linux/seq_file.h>
#include <linux/usb/ch9.h>

#include "core.h"

static const char *ksusb_link_state_name(u32 state)
{
    switch (state) {
    case 0x0: return "U0";
    case 0x1: return "U1";
    case 0x2: return "U2";
    case 0x3: return "U3";
    case 0x4: return "SS.Disabled";
    case 0x5: return "Rx.Detect";
    case 0x6: return "SS.Inactive";
    case 0x7: return "Polling";
    case 0x8: return "Recovery";
    case 0x9: return "Hot Reset";
    case 0xa: return "Compliance";
    case 0xb: return "Loopback";
    default:  return "unknown";
    }
}

static int ksusb_regdump_show(struct seq_file *s, void *unused)
{
    struct ksusb *ks = s->private;

    seq_printf(s, "GCTL   = 0x%08x\\n", ksusb_readl(ks, KSUSB_GCTL));
    seq_printf(s, "GSTS   = 0x%08x\\n", ksusb_readl(ks, KSUSB_GSTS));
    seq_printf(s, "DCTL   = 0x%08x\\n", ksusb_readl(ks, KSUSB_DCTL));
    seq_printf(s, "DSTS   = 0x%08x\\n", ksusb_readl(ks, KSUSB_DSTS));
    seq_printf(s, "DEVTEN = 0x%08x\\n", ksusb_readl(ks, KSUSB_DEVTEN));
    return 0;
}
DEFINE_SHOW_ATTRIBUTE(ksusb_regdump);

static int ksusb_state_show(struct seq_file *s, void *unused)
{
    struct ksusb *ks = s->private;
    u32 dsts = ksusb_readl(ks, KSUSB_DSTS);

    seq_printf(s, "link: %s\\n", ksusb_link_state_name(KSUSB_DSTS_LINK(dsts)));
    seq_printf(s, "speed: %s\\n", usb_speed_string(ks->gadget.speed));
    seq_printf(s, "connected: %u\\n", ks->connected);
    return 0;
}
DEFINE_SHOW_ATTRIBUTE(ksusb_state);

void ksusb_debugfs_init(struct ksusb *ks)
{
    struct dentry *root;

    root = debugfs_create_dir(dev_name(ks->dev), usb_debug_root);
    ks->debug_root = root;

    debugfs_create_file("regdump", 0444, root, ks, &ksusb_regdump_fops);
    debugfs_create_file("state", 0444, root, ks, &ksusb_state_fops);
}
""")

V23["drivers/ksusb/trace.h"] = k("""/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * trace.h - Kestrel KS-U3 trace points
 *
 * Copyright (C) 2023-2025 Kestrel Silicon Oy
 */

#undef TRACE_SYSTEM
#define TRACE_SYSTEM ksusb

#if !defined(__KSUSB_TRACE_H) || defined(TRACE_HEADER_MULTI_READ)
#define __KSUSB_TRACE_H

#include <linux/tracepoint.h>
#include <linux/usb/ch9.h>

#include "core.h"

TRACE_EVENT(ksusb_ctrl_req,
    TP_PROTO(struct usb_ctrlrequest *ctrl),
    TP_ARGS(ctrl),
    TP_STRUCT__entry(
        __field(__u8, bRequestType)
        __field(__u8, bRequest)
        __field(__u16, wValue)
        __field(__u16, wIndex)
        __field(__u16, wLength)
    ),
    TP_fast_assign(
        __entry->bRequestType = ctrl->bRequestType;
        __entry->bRequest = ctrl->bRequest;
        __entry->wValue = le16_to_cpu(ctrl->wValue);
        __entry->wIndex = le16_to_cpu(ctrl->wIndex);
        __entry->wLength = le16_to_cpu(ctrl->wLength);
    ),
    TP_printk("%02x %02x %04x %04x %04x", __entry->bRequestType,
              __entry->bRequest, __entry->wValue, __entry->wIndex,
              __entry->wLength)
);

DECLARE_EVENT_CLASS(ksusb_log_request,
    TP_PROTO(struct ksusb_request *req),
    TP_ARGS(req),
    TP_STRUCT__entry(
        __string(name, req->dep->name)
        __field(struct ksusb_request *, req)
        __field(int, status)
    ),
    TP_fast_assign(
        __assign_str(name);
        __entry->req = req;
        __entry->status = req->req.status;
    ),
    TP_printk("%s: req %p status %d", __get_str(name), __entry->req,
              __entry->status)
);

DEFINE_EVENT(ksusb_log_request, ksusb_ep_queue,
    TP_PROTO(struct ksusb_request *req),
    TP_ARGS(req)
);

DEFINE_EVENT(ksusb_log_request, ksusb_giveback,
    TP_PROTO(struct ksusb_request *req),
    TP_ARGS(req)
);

#endif /* __KSUSB_TRACE_H */

#undef TRACE_INCLUDE_PATH
#define TRACE_INCLUDE_PATH .
#undef TRACE_INCLUDE_FILE
#define TRACE_INCLUDE_FILE trace
#include <trace/define_trace.h>
""")

# ----------------------------------------------------------------------------------------------------------------
# People (fictional) and the commit list. Each commit: key, branch, author, date, subject, body, edits.
# An edit is (path, old, new): `old` must occur exactly once in the file (k() applied to both).
# ----------------------------------------------------------------------------------------------------------------
SOREN = ("Søren Kjærgaard", "soren.kjaergaard@kestrelsi.com")      # upstream maintainer, sends the series
MIRELA = ("Mirela Vasilescu", "mirela.vasilescu@kestrelsi.com")
DANIEL = ("Daniel Okafor", "dokafor@kestrelsi.com")
WEN = ("Wen-Hsuan Lin", "wenhsuan.lin@kestrelsi.com")
TAMAR = ("Tamar Ben-David", "tamar.bendavid@carmelix-embedded.com")
OMER = ("Omer Haddad", "omer.haddad@carmelix-embedded.com")
LIOR = ("Lior Peretz", "lior.peretz@carmelix-embedded.com")

PRE = [  # before v2.3 (reversed to build v2.1/v2.2)
    ("C1", SOREN, "2024-05-27T10:12:00+03:00", "ksusb: core: read the IP revision at probe",
     "Print the controller revision from GUID once at probe so bug reports\nshow which IP drop a board carries.",
     [("drivers/ksusb/core.c",
       "static void ksusb_read_revision(struct ksusb *ks)\n{\n    ks->revision = ksusb_readl(ks, KSUSB_GUID);\n    dev_info(ks->dev, \"KS-U3 device controller, IP revision %u.%02u\\n\",\n             ks->revision >> 8, ks->revision & 0xff);\n}\n\n#define KSUSB_SOFT_RESET_TRIES", "#define KSUSB_SOFT_RESET_TRIES"),
      ("drivers/ksusb/core.c", "    ksusb_read_revision(ks);\n\n    ret = ksusb_core_soft_reset(ks);", "    ret = ksusb_core_soft_reset(ks);")]),
    "v2.1",
    ("C2", DANIEL, "2024-09-16T14:40:00+03:00", "ksusb: gadget: log endpoint type and maxpacket on enable",
     "Makes the enable path visible with dyndbg when a function driver picks\nodd endpoint sizes.",
     [("drivers/ksusb/gadget.c",
       "    dep->enabled = 1;\n    spin_unlock_irqrestore(&ks->lock, flags);\n\n    dev_dbg(ks->dev, \"%s: enabled, type %u maxp %u\\n\", dep->name,\n            dep->type, dep->ep.maxpacket);\n    return 0;\n",
       "    dep->enabled = 1;\n    spin_unlock_irqrestore(&ks->lock, flags);\n\n    return 0;\n")]),
    ("C3", MIRELA, "2024-11-04T09:05:00+02:00", "ksusb: ep0: handle SET_SEL",
     "USB 3.x hosts send SET_SEL after enumeration. Accept the 6-byte data\nstage instead of stalling it.",
     [("drivers/ksusb/ep0.c",
       "static int ksusb_ep0_set_sel(struct ksusb *ks, struct usb_ctrlrequest *ctrl)\n{\n    if (le16_to_cpu(ctrl->wLength) != 6) {\n        dev_err(ks->dev, \"ep0: SET_SEL with wLength %u\\n\",\n                le16_to_cpu(ctrl->wLength));\n        return -EINVAL;\n    }\n\n    ks->ep0.dir_in = false;\n    return ksusb_ep0_start_trans(ks, ks->ep0.buf_dma, 6);\n}\n\nstatic int ksusb_ep0_delegate", "static int ksusb_ep0_delegate"),
      ("drivers/ksusb/ep0.c", "        return ksusb_ep0_set_address(ks, ctrl);\n    case USB_REQ_SET_SEL:\n        return ksusb_ep0_set_sel(ks, ctrl);\n", "        return ksusb_ep0_set_address(ks, ctrl);\n")]),
    "v2.2",
    ("C4", MIRELA, "2025-02-10T11:30:00+02:00", "ksusb: ep0: answer GET_STATUS for endpoints",
     "Report the halt bit for the addressed endpoint instead of failing the\nrequest. Fixes the USB-IF chapter 9 test on GET_STATUS(endpoint).",
     [("drivers/ksusb/ep0.c",
       "    case USB_RECIP_INTERFACE:\n        break;\n    case USB_RECIP_ENDPOINT: {\n        u8 num = le16_to_cpu(ctrl->wIndex) & USB_ENDPOINT_NUMBER_MASK;\n\n        if (num >= KSUSB_NUM_EPS)\n            return -EINVAL;\n        if (ks->eps[num].stalled)\n            status = 1 << USB_ENDPOINT_HALT;\n        break;\n    }\n", "    case USB_RECIP_INTERFACE:\n        break;\n")]),
    ("C5", DANIEL, "2025-04-22T16:20:00+03:00", "ksusb: gadget: wait for the endpoint to stop before giving back",
     "Disabling a busy endpoint gave back requests while the controller was\nstill writing to them. Issue STOP and wait for the endpoint to go idle.",
     [("drivers/ksusb/gadget.c",
       "static int ksusb_ep_stop(struct ksusb_ep *dep)\n{\n    struct ksusb *ks = dep->ks;\n    unsigned long timeout;\n    u32 reg;\n    int ret;\n\n    ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STOP, 0);\n    if (ret)\n        return ret;\n\n    timeout = jiffies + msecs_to_jiffies(100);\n    do {\n        reg = ksusb_readl(ks, KSUSB_DEPSTS(dep->number));\n        if (!(reg & KSUSB_DEPCMD_ACTIVE))\n            return 0;\n        udelay(20);\n    } while (time_before(jiffies, timeout));\n\n    dev_err(ks->dev, \"%s: endpoint stop timed out\\n\", dep->name);\n    return -ETIMEDOUT;\n}\n\nstatic int ksusb_gadget_ep_enable(", "static int ksusb_gadget_ep_enable("),
      ("drivers/ksusb/gadget.c", "    spin_lock_irqsave(&ks->lock, flags);\n    if (dep->busy)\n        ksusb_ep_stop(dep);\n\n    while", "    spin_lock_irqsave(&ks->lock, flags);\n    while")]),
    "v2.3",
]
# PRE edits are written as (path, text_in_v23, text_before): applying them in reverse builds the older tree.

UP = [  # upstream after v2.3 (forward edits)
    ("K1", DANIEL, "2025-07-14T10:00:00+03:00", "ksusb: Kconfig: depend on HAS_DMA",
     "The driver maps every request for DMA; do not offer it on platforms\nwithout DMA support.",
     [("drivers/ksusb/Kconfig", "    depends on USB_GADGET\n", "    depends on USB_GADGET && HAS_DMA\n")]),
    ("N1a", WEN, "2025-09-08T13:15:00+08:00", "ksusb: debugfs: dump the endpoint command registers",
     "Add DEPCMD/DEPSTS of the first four endpoints to regdump; we keep\nneeding them when ep0 hangs.",
     [("drivers/ksusb/debugfs.c",
       "    seq_printf(s, \"DEVTEN = 0x%08x\\n\", ksusb_readl(ks, KSUSB_DEVTEN));\n    return 0;\n",
       "    seq_printf(s, \"DEVTEN = 0x%08x\\n\", ksusb_readl(ks, KSUSB_DEVTEN));\n    for (i = 0; i < 4; i++) {\n        seq_printf(s, \"DEPCMD(%d) = 0x%08x\\n\", i,\n                   ksusb_readl(ks, KSUSB_DEPCMD(i)));\n        seq_printf(s, \"DEPSTS(%d) = 0x%08x\\n\", i,\n                   ksusb_readl(ks, KSUSB_DEPSTS(i)));\n    }\n    return 0;\n"),
      ("drivers/ksusb/debugfs.c", "    struct ksusb *ks = s->private;\n\n    seq_printf(s, \"GCTL",
       "    struct ksusb *ks = s->private;\n    int i;\n\n    seq_printf(s, \"GCTL")]),
    ("N1b", WEN, "2025-09-22T09:40:00+08:00", "ksusb: debugfs: convert regdump to debugfs_regset32",
     "debugfs already knows how to print a register block. Drop the open-coded\nshow function and describe the registers instead.",
     [("drivers/ksusb/debugfs.c",
       "static int ksusb_regdump_show(struct seq_file *s, void *unused)\n{\n    struct ksusb *ks = s->private;\n    int i;\n\n    seq_printf(s, \"GCTL   = 0x%08x\\n\", ksusb_readl(ks, KSUSB_GCTL));\n    seq_printf(s, \"GSTS   = 0x%08x\\n\", ksusb_readl(ks, KSUSB_GSTS));\n    seq_printf(s, \"DCTL   = 0x%08x\\n\", ksusb_readl(ks, KSUSB_DCTL));\n    seq_printf(s, \"DSTS   = 0x%08x\\n\", ksusb_readl(ks, KSUSB_DSTS));\n    seq_printf(s, \"DEVTEN = 0x%08x\\n\", ksusb_readl(ks, KSUSB_DEVTEN));\n    for (i = 0; i < 4; i++) {\n        seq_printf(s, \"DEPCMD(%d) = 0x%08x\\n\", i,\n                   ksusb_readl(ks, KSUSB_DEPCMD(i)));\n        seq_printf(s, \"DEPSTS(%d) = 0x%08x\\n\", i,\n                   ksusb_readl(ks, KSUSB_DEPSTS(i)));\n    }\n    return 0;\n}\nDEFINE_SHOW_ATTRIBUTE(ksusb_regdump);\n",
       "#define dump_register(nm)                       \\\n{                                               \\\n    .name   = __stringify(nm),                  \\\n    .offset = KSUSB_##nm,                       \\\n}\n\nstatic const struct debugfs_reg32 ksusb_regs[] = {\n    dump_register(GCTL),\n    dump_register(GSTS),\n    dump_register(DCTL),\n    dump_register(DSTS),\n    dump_register(DEVTEN),\n    dump_register(DEPCMD(0)),\n    dump_register(DEPSTS(0)),\n    dump_register(DEPCMD(1)),\n    dump_register(DEPSTS(1)),\n};\n"),
      ("drivers/ksusb/debugfs.c",
       "    struct dentry *root;\n\n    root = debugfs_create_dir(dev_name(ks->dev), usb_debug_root);\n    ks->debug_root = root;\n\n    debugfs_create_file(\"regdump\", 0444, root, ks, &ksusb_regdump_fops);\n",
       "    struct debugfs_regset32 *regset;\n    struct dentry *root;\n\n    root = debugfs_create_dir(dev_name(ks->dev), usb_debug_root);\n    ks->debug_root = root;\n\n    regset = devm_kzalloc(ks->dev, sizeof(*regset), GFP_KERNEL);\n    if (regset) {\n        regset->regs = ksusb_regs;\n        regset->nregs = ARRAY_SIZE(ksusb_regs);\n        regset->base = ks->regs;\n        debugfs_create_regset32(\"regdump\", 0444, root, regset);\n    }\n")]),
    ("N2", DANIEL, "2025-10-13T15:05:00+03:00", "ksusb: trace: record length and actual in request events",
     "Show how much of a request completed; status alone does not tell a\nshort packet from a full one.",
     [("drivers/ksusb/trace.h",
       "        __field(struct ksusb_request *, req)\n        __field(int, status)\n    ),\n    TP_fast_assign(\n        __assign_str(name);\n        __entry->req = req;\n        __entry->status = req->req.status;\n    ),\n    TP_printk(\"%s: req %p status %d\", __get_str(name), __entry->req,\n              __entry->status)\n",
       "        __field(struct ksusb_request *, req)\n        __field(unsigned int, actual)\n        __field(unsigned int, length)\n        __field(int, status)\n    ),\n    TP_fast_assign(\n        __assign_str(name);\n        __entry->req = req;\n        __entry->actual = req->req.actual;\n        __entry->length = req->req.length;\n        __entry->status = req->req.status;\n    ),\n    TP_printk(\"%s: req %p length %u/%u status %d\", __get_str(name),\n              __entry->req, __entry->actual, __entry->length,\n              __entry->status)\n")]),
]

SERIES = [  # the v2 series, in upstream order = patch number
    ("P1", SOREN, "2026-09-29T10:02:00+02:00", "ksusb: core: poll soft reset with readl_poll_timeout()",
     "The soft reset loop counted 1000 iterations of cpu_relax(), which is\nanywhere between 4 us and 60 us depending on the CPU clock. The databook\nallows the reset up to 50 ms. Poll the register with a real timeout.",
     [("drivers/ksusb/core.c", "#include <linux/io.h>\n", "#include <linux/io.h>\n#include <linux/iopoll.h>\n"),
      ("drivers/ksusb/core.c",
       "#define KSUSB_SOFT_RESET_TRIES  1000\n\nint ksusb_core_soft_reset(struct ksusb *ks)\n{\n    int retries = KSUSB_SOFT_RESET_TRIES;\n    u32 reg;\n\n    reg = ksusb_readl(ks, KSUSB_GCTL);\n    ksusb_writel(ks, KSUSB_GCTL, reg | KSUSB_GCTL_CORESOFTRESET);\n\n    do {\n        reg = ksusb_readl(ks, KSUSB_GCTL);\n        if (!(reg & KSUSB_GCTL_CORESOFTRESET))\n            return 0;\n        cpu_relax();\n    } while (--retries);\n\n    dev_err(ks->dev, \"soft reset did not complete\\n\");\n    return -ETIMEDOUT;\n}\n",
       "#define KSUSB_SOFT_RESET_TIMEOUT_US      50000\n\nint ksusb_core_soft_reset(struct ksusb *ks)\n{\n    u32 reg;\n    int ret;\n\n    reg = ksusb_readl(ks, KSUSB_GCTL);\n    ksusb_writel(ks, KSUSB_GCTL, reg | KSUSB_GCTL_CORESOFTRESET);\n\n    ret = readl_poll_timeout(ks->regs + KSUSB_GCTL, reg,\n                             !(reg & KSUSB_GCTL_CORESOFTRESET), 20,\n                             KSUSB_SOFT_RESET_TIMEOUT_US);\n    if (ret)\n        dev_err(ks->dev, \"soft reset did not complete\\n\");\n    return ret;\n}\n")]),
    ("P2", MIRELA, "2026-09-30T14:21:00+03:00", "ksusb: ep0: factor out ksusb_ep0_stall_and_restart()",
     "Every error path on ep0 stalls and then re-arms the setup stage. Give\nthat pair a name so new error paths cannot forget the second half.\n\nNo functional change.",
     [("drivers/ksusb/ep0.c",
       "    ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STALL, 0);\n    dep->stalled = 1;\n}\n",
       "    ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STALL, 0);\n    dep->stalled = 1;\n}\n\nstatic void ksusb_ep0_stall_and_restart(struct ksusb *ks)\n{\n    ksusb_ep0_stall(ks);\n    ksusb_ep0_prepare_setup(ks);\n}\n"),
      ("drivers/ksusb/ep0.c",
       "        dev_dbg(ks->dev, \"ep0: setup with no gadget driver bound\\n\");\n        ksusb_ep0_stall(ks);\n        ksusb_ep0_prepare_setup(ks);\n",
       "        dev_dbg(ks->dev, \"ep0: setup with no gadget driver bound\\n\");\n        ksusb_ep0_stall_and_restart(ks);\n"),
      ("drivers/ksusb/ep0.c",
       "        dev_dbg(ks->dev, \"ep0: request %02x.%02x failed: %d\\n\",\n                ctrl->bRequestType, ctrl->bRequest, ret);\n        ksusb_ep0_stall(ks);\n        ksusb_ep0_prepare_setup(ks);\n",
       "        dev_dbg(ks->dev, \"ep0: request %02x.%02x failed: %d\\n\",\n                ctrl->bRequestType, ctrl->bRequest, ret);\n        ksusb_ep0_stall_and_restart(ks);\n"),
      ("drivers/ksusb/ep0.c",
       "        dev_err(ks->dev, \"ep0: queue in state %d\\n\", ks->ep0.state);\n        ksusb_ep0_stall(ks);\n        ksusb_ep0_prepare_setup(ks);\n",
       "        dev_err(ks->dev, \"ep0: queue in state %d\\n\", ks->ep0.state);\n        ksusb_ep0_stall_and_restart(ks);\n")]),
    ("P3", WEN, "2026-10-01T08:47:00+08:00", "ksusb: debugfs: print the raw link state next to its name",
     "\"unknown\" is not much help when the link is in a state the table does\nnot list. Print the 4-bit value as well.",
     [("drivers/ksusb/debugfs.c",
       "    seq_printf(s, \"link: %s\\n\", ksusb_link_state_name(KSUSB_DSTS_LINK(dsts)));\n",
       "    seq_printf(s, \"link: %s (0x%x)\\n\", ksusb_link_state_name(KSUSB_DSTS_LINK(dsts)),\n               KSUSB_DSTS_LINK(dsts));\n")]),
    ("P4", MIRELA, "2026-10-02T11:10:00+03:00", "ksusb: ep0: remember wLength of the pending setup",
     "The data stage is queued by the function driver later on. Keep the\nwLength of the setup packet so that path can be checked against it.",
     [("drivers/ksusb/core.h", "    struct usb_ctrlrequest  setup;\n", "    struct usb_ctrlrequest  setup;\n    u16                     pending_len;\n"),
      ("drivers/ksusb/ep0.c",
       "    ks->ep0.three_stage = !!ctrl->wLength;\n",
       "    ks->ep0.pending_len = le16_to_cpu(ctrl->wLength);\n    ks->ep0.three_stage = ks->ep0.pending_len != 0;\n"),
      ("drivers/ksusb/ep0.c",
       "        ksusb_ep0_stall_and_restart(ks);\n        return -EINVAL;\n    }\n\n    req->pending = 1;\n",
       "        ksusb_ep0_stall_and_restart(ks);\n        return -EINVAL;\n    }\n    if (!ks->ep0.pending_len && req->req.length)\n        dev_dbg(ks->dev, \"ep0: data queued without a data stage\\n\");\n\n    req->pending = 1;\n")]),
    ("P5", DANIEL, "2026-10-05T15:33:00+03:00", "ksusb: gadget: poll endpoint stop with readl_poll_timeout_atomic()",
     "ksusb_ep_stop() runs under the controller lock with interrupts off,\nwhere jiffies does not advance on a single-CPU system. The 100 ms loop\nthen never ends. Use readl_poll_timeout_atomic(), which counts delays.",
     [("drivers/ksusb/gadget.c", "#include <linux/dma-mapping.h>\n", "#include <linux/dma-mapping.h>\n#include <linux/iopoll.h>\n"),
      ("drivers/ksusb/gadget.c",
       "#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)\n",
       "#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)\n\n#define KSUSB_EP_STOP_TIMEOUT_US        100000\n"),
      ("drivers/ksusb/gadget.c",
       "    struct ksusb *ks = dep->ks;\n    unsigned long timeout;\n    u32 reg;\n    int ret;\n\n    ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STOP, 0);\n    if (ret)\n        return ret;\n\n    timeout = jiffies + msecs_to_jiffies(100);\n    do {\n        reg = ksusb_readl(ks, KSUSB_DEPSTS(dep->number));\n        if (!(reg & KSUSB_DEPCMD_ACTIVE))\n            return 0;\n        udelay(20);\n    } while (time_before(jiffies, timeout));\n\n    dev_err(ks->dev, \"%s: endpoint stop timed out\\n\", dep->name);\n    return -ETIMEDOUT;\n}\n",
       "    struct ksusb *ks = dep->ks;\n    u32 reg;\n    int ret;\n\n    ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STOP, 0);\n    if (ret)\n        return ret;\n\n    ret = readl_poll_timeout_atomic(ks->regs + KSUSB_DEPSTS(dep->number), reg,\n                                    !(reg & KSUSB_DEPCMD_ACTIVE), 20,\n                                    KSUSB_EP_STOP_TIMEOUT_US);\n    if (ret)\n        dev_err(ks->dev, \"%s: endpoint stop timed out\\n\", dep->name);\n    return ret;\n}\n")]),
    ("P6", SOREN, "2026-10-06T09:55:00+02:00", "ksusb: ep0: remove KS-U2 leftovers",
     "The KS-U2 is long gone. Drop the comment about its SET_ADDRESS delay\nand the debug message that only fired on its broken bind sequence.",
     [("drivers/ksusb/ep0.c",
       " * else goes to the gadget driver. The KS-U2 needed a 2 ms delay after\n * SET_ADDRESS here; the KS-U3 latches the address in hardware.\n */\n",
       " * else goes to the gadget driver.\n */\n"),
      ("drivers/ksusb/ep0.c",
       "    if (!ks->driver) {\n        dev_dbg(ks->dev, \"ep0: setup with no gadget driver bound\\n\");\n        ksusb_ep0_stall_and_restart(ks);\n",
       "    if (!ks->driver) {\n        ksusb_ep0_stall_and_restart(ks);\n")]),
    ("P7", MIRELA, "2026-10-08T10:41:00+03:00", "ksusb: ep0: reject a data stage longer than wLength",
     "A function driver that queues more than the host asked for makes the\ncontroller send past the end of the data stage. Stall and restart\ninstead of only printing a debug message.",
     [("drivers/ksusb/ep0.c",
       "    if (!ks->ep0.pending_len && req->req.length)\n        dev_dbg(ks->dev, \"ep0: data queued without a data stage\\n\");\n",
       "    if (req->req.length > ks->ep0.pending_len) {\n        dev_warn_ratelimited(ks->dev, \"ep0: data stage %u longer than wLength %u\\n\",\n                             req->req.length, ks->ep0.pending_len);\n        ksusb_ep0_stall_and_restart(ks);\n        return -EINVAL;\n    }\n")]),
    ("P8", DANIEL, "2026-10-09T13:12:00+03:00", "ksusb: trace: show the zero-length flag in request events",
     "Bulk IN transfers that end on a packet boundary need req->zero; show it\nnext to the length so missing ZLPs are visible in the trace.",
     [("drivers/ksusb/trace.h",
       "        __field(unsigned int, length)\n        __field(int, status)\n",
       "        __field(unsigned int, length)\n        __field(bool, zero)\n        __field(int, status)\n"),
      ("drivers/ksusb/trace.h",
       "        __entry->length = req->req.length;\n",
       "        __entry->length = req->req.length;\n        __entry->zero = req->req.zero;\n"),
      ("drivers/ksusb/trace.h",
       "    TP_printk(\"%s: req %p length %u/%u status %d\", __get_str(name),\n              __entry->req, __entry->actual, __entry->length,\n              __entry->status)\n",
       "    TP_printk(\"%s: req %p length %u/%u%s status %d\", __get_str(name),\n              __entry->req, __entry->actual, __entry->length,\n              __entry->zero ? \" zlp\" : \"\", __entry->status)\n")]),
    ("P9", MIRELA, "2026-10-12T16:05:00+03:00", "ksusb: ep0: bound the data stage by the ep0 buffer",
     "A control OUT request with wLength above 512 is accepted and the data\nstage lands in the 512-byte ep0 buffer, overwriting whatever follows\nit. A host can trigger this before any function driver is involved.\n\nFrom the host's point of view the transfer then ends early; that is\nfine, the request is invalid anyway.\n\nCheck the queued length against the buffer as well as against wLength.",
     [("drivers/ksusb/ep0.c",
       "    if (req->req.length > ks->ep0.pending_len) {\n",
       "    if (req->req.length > ks->ep0.pending_len ||\n        req->req.length > KSUSB_EP0_BUF_SIZE) {\n")]),
    ("P10", DANIEL, "2026-10-14T10:18:00+03:00", "ksusb: gadget: add ksusb_ep_dequeue_all()",
     "ep_disable open-codes the loop that gives back every queued request.\nThe disconnect path needs the same loop; move it into a helper first.",
     [("drivers/ksusb/gadget.c",
       "    spin_unlock(&ks->lock);\n    usb_gadget_giveback_request(&dep->ep, &req->req);\n    spin_lock(&ks->lock);\n}\n",
       "    spin_unlock(&ks->lock);\n    usb_gadget_giveback_request(&dep->ep, &req->req);\n    spin_lock(&ks->lock);\n}\n\nstatic void ksusb_ep_dequeue_all(struct ksusb_ep *dep)\n{\n    struct ksusb_request *req;\n\n    while (!list_empty(&dep->queue)) {\n        req = list_first_entry(&dep->queue, struct ksusb_request, list);\n        ksusb_gadget_giveback(dep, req, -ESHUTDOWN);\n    }\n}\n"),
      ("drivers/ksusb/gadget.c",
       "    struct ksusb *ks = dep->ks;\n    struct ksusb_request *req;\n    unsigned long flags;\n\n    spin_lock_irqsave(&ks->lock, flags);\n    if (dep->busy)\n        ksusb_ep_stop(dep);\n\n    while (!list_empty(&dep->queue)) {\n        req = list_first_entry(&dep->queue, struct ksusb_request, list);\n        ksusb_gadget_giveback(dep, req, -ESHUTDOWN);\n    }\n",
       "    struct ksusb *ks = dep->ks;\n    unsigned long flags;\n\n    spin_lock_irqsave(&ks->lock, flags);\n    if (dep->busy)\n        ksusb_ep_stop(dep);\n\n    ksusb_ep_dequeue_all(dep);\n")]),
    ("P11", DANIEL, "2026-10-15T14:50:00+03:00", "ksusb: gadget: give back queued requests on disconnect",
     "After a disconnect the function driver waits for requests that the\ncontroller will never complete. Give them back with -ESHUTDOWN before\ncalling ->disconnect().",
     [("drivers/ksusb/gadget.c",
       "static void ksusb_ep_dequeue_all(struct ksusb_ep *dep)\n{\n    struct ksusb_request *req;\n\n    while (!list_empty(&dep->queue)) {\n        req = list_first_entry(&dep->queue, struct ksusb_request, list);\n        ksusb_gadget_giveback(dep, req, -ESHUTDOWN);\n",
       "static void ksusb_ep_dequeue_all(struct ksusb_ep *dep, int status)\n{\n    struct ksusb_request *req;\n\n    while (!list_empty(&dep->queue)) {\n        req = list_first_entry(&dep->queue, struct ksusb_request, list);\n        ksusb_gadget_giveback(dep, req, status);\n"),
      ("drivers/ksusb/gadget.c", "    ksusb_ep_dequeue_all(dep);\n", "    ksusb_ep_dequeue_all(dep, -ESHUTDOWN);\n"),
      ("drivers/ksusb/gadget.c",
       "    struct usb_gadget_driver *driver = ks->driver;\n\n    ks->connected = 0;\n    ks->gadget.speed = USB_SPEED_UNKNOWN;\n    usb_gadget_set_state(&ks->gadget, USB_STATE_NOTATTACHED);\n",
       "    struct usb_gadget_driver *driver = ks->driver;\n    int i;\n\n    ks->connected = 0;\n    ks->gadget.speed = USB_SPEED_UNKNOWN;\n    usb_gadget_set_state(&ks->gadget, USB_STATE_NOTATTACHED);\n\n    for (i = 1; i < KSUSB_NUM_EPS; i++)\n        ksusb_ep_dequeue_all(&ks->eps[i], -ESHUTDOWN);\n")]),
    ("P12", WEN, "2026-10-16T09:30:00+08:00", "ksusb: debugfs: add a link_state file",
     "Test rigs poll the link state every few milliseconds; parsing it out of\nthe state file is clumsy. Give it a file of its own and keep the state\nfile to the name only.",
     [("drivers/ksusb/debugfs.c",
       "    seq_printf(s, \"link: %s (0x%x)\\n\", ksusb_link_state_name(KSUSB_DSTS_LINK(dsts)),\n               KSUSB_DSTS_LINK(dsts));\n",
       "    seq_printf(s, \"link: %s\\n\", ksusb_link_state_name(KSUSB_DSTS_LINK(dsts)));\n"),
      ("drivers/ksusb/debugfs.c",
       "DEFINE_SHOW_ATTRIBUTE(ksusb_state);\n",
       "DEFINE_SHOW_ATTRIBUTE(ksusb_state);\n\nstatic int ksusb_link_state_show(struct seq_file *s, void *unused)\n{\n    struct ksusb *ks = s->private;\n    u32 link = KSUSB_DSTS_LINK(ksusb_readl(ks, KSUSB_DSTS));\n\n    seq_printf(s, \"%s 0x%x\\n\", ksusb_link_state_name(link), link);\n    return 0;\n}\nDEFINE_SHOW_ATTRIBUTE(ksusb_link_state);\n"),
      ("drivers/ksusb/debugfs.c",
       "        debugfs_create_regset32(\"regdump\", 0444, root, regset);\n    }\n    debugfs_create_file(\"state\", 0444, root, ks, &ksusb_state_fops);\n",
       "        debugfs_create_regset32(\"regdump\", 0444, root, regset);\n    }\n    debugfs_create_file(\"state\", 0444, root, ks, &ksusb_state_fops);\n    debugfs_create_file(\"link_state\", 0444, root, ks, &ksusb_link_state_fops);\n")]),
]

UP_AFTER = [
    ("X1", SOREN, "2026-11-27T12:00:00+02:00", "ksusb: README: series go to the list, not to me",
     "", [("README.md", "Maintainer: Søren Kjærgaard <soren.kjaergaard@kestrelsi.com>\n",
           "Maintainer: Søren Kjærgaard <soren.kjaergaard@kestrelsi.com>\nPlease send patches to the list, not to the maintainer directly.\n")]),
]

VENDOR_515 = [  # bsp-5.15, forked at v2.3
    ("V2", LIOR, "2025-07-08T09:14:00+03:00", "BSP: ksusb: core: KG-300 rev A VBUS sense quirk (BSP-1371)",
     "Rev A KG-300 boards route VBUS sense through an inverter. Flip the\npolarity bit before the soft reset when the quirk is set.",
     [("drivers/ksusb/core.c",
       "    return IRQ_HANDLED;\n}\n\n",
       "    return IRQ_HANDLED;\n}\n\nstatic bool kg300_vbus_quirk;\nmodule_param(kg300_vbus_quirk, bool, 0444);\nMODULE_PARM_DESC(kg300_vbus_quirk, \"KG-300 rev A: VBUS sense is inverted\");\n\nstatic void ksusb_kg300_fixup(struct ksusb *ks)\n{\n    u32 reg;\n\n    if (!kg300_vbus_quirk)\n        return;\n\n    reg = ksusb_readl(ks, KSUSB_GCTL);\n    ksusb_writel(ks, KSUSB_GCTL, reg | BIT(12));\n    dev_info(ks->dev, \"KG-300 rev A VBUS quirk enabled\\n\");\n}\n\n"),
      ("drivers/ksusb/core.c", "    ksusb_read_revision(ks);\n\n", "    ksusb_read_revision(ks);\n    ksusb_kg300_fixup(ks);\n\n")]),
    ("V1", TAMAR, "2025-09-15T17:02:00+03:00", "BSP: ksusb: gadget: raise endpoint stop timeout to 200 ms (BSP-1442)",
     "KG-310 gateways behind the Moxa-style industrial hubs see endpoint stop\ntake up to 160 ms after a hub port reset. 100 ms times out and leaves\nthe endpoint half-disabled.",
     [("drivers/ksusb/gadget.c",
       "    timeout = jiffies + msecs_to_jiffies(100);\n",
       "    timeout = jiffies + msecs_to_jiffies(200); /* KG-310 hubs, BSP-1442 */\n")]),
    ("V3", OMER, "2025-10-02T11:45:00+03:00", "BSP: ksusb: ep0: rate-limit failed request messages (BSP-1388)",
     "A misbehaving host on the test rack floods the log with failed vendor\nrequests. Rate-limit the message.",
     [("drivers/ksusb/ep0.c",
       "        dev_dbg(ks->dev, \"ep0: request %02x.%02x failed: %d\\n\",\n",
       "        dev_dbg_ratelimited(ks->dev, \"ep0: request %02x.%02x failed: %d\\n\",\n")]),
    ("V4", TAMAR, "2026-02-11T10:30:00+02:00", "BSP: ksusb: gadget: mask device events on disconnect (BSP-1457)",
     "After a KG-310 hub reset the controller raises a burst of stale events\nbefore VBUS drops. Mask device events on disconnect; connect done\nunmasks them again.",
     [("drivers/ksusb/gadget.c",
       "    usb_gadget_set_state(&ks->gadget, USB_STATE_NOTATTACHED);\n\n    if (driver && driver->disconnect) {\n",
       "    usb_gadget_set_state(&ks->gadget, USB_STATE_NOTATTACHED);\n    /* KG-310 hub resets: mask device events until the next connect */\n    ksusb_writel(ks, KSUSB_DEVTEN, 0);\n\n    if (driver && driver->disconnect) {\n")]),
    ("V5", LIOR, "2026-06-03T08:20:00+03:00", "BSP: ksusb: Kconfig: build as a module on KG-3xx (BSP-1419)",
     "", [("drivers/ksusb/Kconfig", "    depends on USB_GADGET\n", "    depends on USB_GADGET\n    default m if ARCH_KESTREL\n")]),
]

VENDOR_510 = [  # bsp-5.10, forked at v2.2
    ("W1", LIOR, "2024-12-10T10:00:00+02:00", "BSP 5.10: ksusb: core: KG-300 rev A VBUS sense quirk (BSP-1102)",
     "", [("drivers/ksusb/core.c", "    ksusb_read_revision(ks);\n\n",
           "    ksusb_read_revision(ks);\n    if (of_property_read_bool(dev->of_node, \"carmelix,vbus-inverted\"))\n        ksusb_writel(ks, KSUSB_GCTL, ksusb_readl(ks, KSUSB_GCTL) | BIT(12));\n\n")]),
    ("W2", OMER, "2025-03-03T14:30:00+02:00", "BSP 5.10: ksusb: ep0: log the setup packet on stall (BSP-1210)",
     "", [("drivers/ksusb/ep0.c",
           "        dev_dbg(ks->dev, \"ep0: request %02x.%02x failed: %d\\n\",\n                ctrl->bRequestType, ctrl->bRequest, ret);\n",
           "        dev_info(ks->dev, \"ep0: request %02x.%02x %04x %04x %u failed: %d\\n\",\n                 ctrl->bRequestType, ctrl->bRequest,\n                 le16_to_cpu(ctrl->wValue), le16_to_cpu(ctrl->wIndex),\n                 le16_to_cpu(ctrl->wLength), ret);\n")]),
]

MOVED = [  # one more vendor commit on bsp-5.15 after the bundle was made (check-only bundle)
    ("V6", OMER, "2026-12-03T09:10:00+02:00", "BSP: ksusb: gadget: make the endpoint stop timeout a module parameter (BSP-1460)",
     "Field units with the newer hub firmware are fine with 100 ms; let the\nimage set it.",
     [("drivers/ksusb/gadget.c",
       "#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)\n",
       "#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)\n\nstatic unsigned int ep_stop_timeout_ms = 200;\nmodule_param(ep_stop_timeout_ms, uint, 0644);\n"),
      ("drivers/ksusb/gadget.c",
       "    timeout = jiffies + msecs_to_jiffies(200); /* KG-310 hubs, BSP-1442 */\n",
       "    timeout = jiffies + msecs_to_jiffies(ep_stop_timeout_ms);\n")]),
]

TAGS = {"v2.1": "2024-06-10T12:00:00+03:00", "v2.2": "2024-11-25T12:00:00+02:00", "v2.3": "2025-05-19T12:00:00+03:00"}

# Tamar's hand resolution of patch 5 on bsp-5.15: upstream's poll helper, vendor's 200 ms.
HANDFIX_EDITS = [
    ("#include <linux/dma-mapping.h>\n", "#include <linux/dma-mapping.h>\n#include <linux/iopoll.h>\n"),
    ("#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)\n",
     "#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)\n\n/* 200 ms, not upstream's 100 ms: KG-310 hubs, BSP-1442 */\n#define KSUSB_EP_STOP_TIMEOUT_US        200000\n"),
    ("    struct ksusb *ks = dep->ks;\n    unsigned long timeout;\n    u32 reg;\n    int ret;\n\n    ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STOP, 0);\n    if (ret)\n        return ret;\n\n    timeout = jiffies + msecs_to_jiffies(200); /* KG-310 hubs, BSP-1442 */\n    do {\n        reg = ksusb_readl(ks, KSUSB_DEPSTS(dep->number));\n        if (!(reg & KSUSB_DEPCMD_ACTIVE))\n            return 0;\n        udelay(20);\n    } while (time_before(jiffies, timeout));\n\n    dev_err(ks->dev, \"%s: endpoint stop timed out\\n\", dep->name);\n    return -ETIMEDOUT;\n}\n",
     "    struct ksusb *ks = dep->ks;\n    u32 reg;\n    int ret;\n\n    ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STOP, 0);\n    if (ret)\n        return ret;\n\n    ret = readl_poll_timeout_atomic(ks->regs + KSUSB_DEPSTS(dep->number), reg,\n                                    !(reg & KSUSB_DEPCMD_ACTIVE), 20,\n                                    KSUSB_EP_STOP_TIMEOUT_US);\n    if (ret)\n        dev_err(ks->dev, \"%s: endpoint stop timed out\\n\", dep->name);\n    return ret;\n}\n"),
]

PNUM = {c[0]: i + 1 for i, c in enumerate(SERIES)}          # P1 -> 1 ...


# ----------------------------------------------------------------------------------------------------------------
# git plumbing
# ----------------------------------------------------------------------------------------------------------------
class Git:
    def __init__(self, home):
        self.env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "LC_ALL": "C", "TZ": "UTC",
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": str(Path(home) / "gitconfig"),
        }
        (Path(home) / "gitconfig").write_text(
            "[core]\n\tabbrev = 7\n\tautocrlf = false\n[init]\n\tdefaultBranch = main\n[pack]\n\tthreads = 1\n"
            "[commit]\n\tgpgsign = false\n[tag]\n\tgpgsign = false\n[advice]\n\tdetachedHead = false\n"
            "[user]\n\tname = Generator\n\temail = gen@localhost\n[merge]\n\tconflictstyle = merge\n", encoding="utf-8")

    def __call__(self, cwd, *args, env=None, check=True, inp=None):
        e = dict(self.env)
        if env:
            e.update(env)
        r = subprocess.run(["git", *args], cwd=str(cwd), env=e, capture_output=True,
                           input=inp.encode() if isinstance(inp, str) else inp)
        if check and r.returncode:
            raise SystemExit(f"git {' '.join(args)} failed in {cwd}:\n{r.stderr.decode(errors='replace')}")
        return r

    def out(self, cwd, *args, **kw):
        return self(cwd, *args, **kw).stdout.decode("utf-8")


def who(person, date, committer=None, cdate=None):
    c = committer or person
    return {"GIT_AUTHOR_NAME": person[0], "GIT_AUTHOR_EMAIL": person[1], "GIT_AUTHOR_DATE": date,
            "GIT_COMMITTER_NAME": c[0], "GIT_COMMITTER_EMAIL": c[1], "GIT_COMMITTER_DATE": cdate or date}


def apply_edits(tree, edits, reverse=False):
    for path, old, new in (reversed(edits) if reverse else edits):
        old, new = k(old), k(new)
        if reverse:
            old, new = new, old
        text = tree[path]
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"edit on {path}: expected 1 match, got {n}:\n{old[:200]}")
        tree[path] = text.replace(old, new)


def write_tree(repo, tree):
    for p in [p for p in repo.rglob("*") if p.is_file() and ".git" not in p.parts]:
        p.unlink()
    for path, text in tree.items():
        f = repo / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))


def commit(git, repo, tree, c, committer=None, cdate=None):
    key, person, date, subject, body, edits = c
    apply_edits(tree, edits)
    write_tree(repo, tree)
    git(repo, "add", "-A")
    msg = subject + ("\n\n" + body if body else "") + "\n\nSigned-off-by: %s <%s>\n" % person
    if committer and committer != person:
        msg += "Signed-off-by: %s <%s>\n" % committer
    git(repo, "commit", "-q", "-F", "-", inp=msg, env=who(person, date, committer, cdate))
    return git.out(repo, "rev-parse", "HEAD").strip()


# ----------------------------------------------------------------------------------------------------------------
# History
# ----------------------------------------------------------------------------------------------------------------
def build_history(git, repo):
    git(repo, "init", "-q")
    tree = dict(V23)
    pre = [c for c in PRE if isinstance(c, tuple)]
    for c in reversed(pre):
        apply_edits(tree, c[5])                        # v2.3 text -> older text
    write_tree(repo, tree)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-F", "-", env=who(SOREN, "2024-03-04T09:00:00+02:00"),
        inp="ksusb: initial import of the KS-U3 device controller driver\n\n"
            "Driver for the USB 3.2 Gen 1 device controller in the KS-U3 SoC family,\n"
            "split out of the Kestrel BSP so other kernels can carry it.\n\n"
            "Signed-off-by: %s <%s>\n" % SOREN)
    ids, snaps = {}, {}
    for c in PRE:
        if isinstance(c, str):
            git(repo, "tag", "-a", c, "-m", "ksusb " + c[1:], env=who(SOREN, TAGS[c]))
            snaps[c] = dict(tree)
            continue
        fwd = (c[0], c[1], c[2], c[3], c[4], [(p, new, old) for (p, old, new) in c[5]])
        ids[c[0]] = commit(git, repo, tree, fwd, committer=SOREN)
    for c in UP:
        ids[c[0]] = commit(git, repo, tree, c, committer=SOREN)
    for i, c in enumerate(SERIES):
        ids[c[0]] = commit(git, repo, tree, c, committer=SOREN, cdate="2026-11-24T14:%02d:00+01:00" % (10 + i))
    for c in UP_AFTER:
        ids[c[0]] = commit(git, repo, tree, c, committer=SOREN)
    snaps["main"] = dict(tree)
    # vendor branches
    for branch, base, commits in (("bsp-5.10", "v2.2", VENDOR_510), ("bsp-5.15", "v2.3", VENDOR_515)):
        git(repo, "checkout", "-q", "-b", branch, base)
        vt = dict(snaps[base])
        for c in commits:
            ids[c[0]] = commit(git, repo, vt, c)
        snaps[branch] = vt
    return ids, snaps


# ----------------------------------------------------------------------------------------------------------------
# The series as a mailing-list thread (public-inbox style mboxrd)
# ----------------------------------------------------------------------------------------------------------------
LIST = "ksusb@lists.kestrelsi.org"
COVER_ID = "20261118083100.41207-1-soren.kjaergaard@kestrelsi.com"


def msgid(n):
    return "20261118083100.41207-%d-soren.kjaergaard@kestrelsi.com" % (n + 1)


def split_format_patch(text, shas):
    """Split `git format-patch --stdout` output at its 'From <sha> Mon Sep 17 ...' lines."""
    parts, cur = [], None
    for line in text.split("\n"):
        m = re.match(r"^From ([0-9a-f]{40}) Mon Sep 17 00:00:00 2001$", line)
        if m and m.group(1) in shas:
            if cur is not None:
                parts.append("\n".join(cur))
            cur = []
            continue
        cur.append(line)
    parts.append("\n".join(cur))
    return parts


def split_headers(msg):
    head, body = msg.split("\n\n", 1)
    hdrs, cur = [], None
    for line in head.split("\n"):
        if line[:1] in (" ", "\t") and hdrs:
            hdrs[-1] = (hdrs[-1][0], hdrs[-1][1] + "\n" + line)
        else:
            name, val = line.split(":", 1)
            hdrs.append((name, val.lstrip(" ")))
    return hdrs, body


def mboxrd_escape(body):
    return "\n".join((">" + l) if re.match(r"^>*From ", l) else l for l in body.split("\n"))


def build_mbox(git, repo, ids):
    first, last = ids["N2"], ids["P12"]
    out = git.out(repo, "format-patch", "--stdout", "-v2", "--cover-letter", "--base=" + first,
                  "--from=%s <%s>" % SOREN, "--signature=2.47.1", "--no-renames", f"{first}..{last}")
    shas = set(ids.values()) | {git.out(repo, "rev-parse", last).strip()}
    msgs = [m for m in split_format_patch(out, shas) if m.strip()]
    assert len(msgs) == 13, len(msgs)
    cover_h, cover_b = split_headers(msgs[0])
    cover_b = cover_b.replace("*** BLURB HERE ***",
        "Hi,\n\n"
        "v2 of the ep0/gadget fixes we found while chasing the stuck-endpoint\n"
        "reports on the KS-U3 EVK. Patch 9 is the ep0 buffer overrun that the\n"
        "security team asked us to get out quickly; the rest are fixes and the\n"
        "cleanups they sit on. Patches 3, 8 and 12 are small debug improvements\n"
        "that came out of the same hunt.\n\n"
        "The series is on top of main (base-commit below), which already has\n"
        "Wen-Hsuan's debugfs and trace series.\n\n"
        "Changes since v1:\n"
        " - 7/12: stall and restart instead of only warning (Wen-Hsuan)\n"
        " - 9/12: also check against the buffer for IN requests (Mirela)\n"
        " - 11/12: use the new helper from 10/12 (Daniel)\n\n"
        "Søren")
    subj_cover = "[PATCH v2 00/12] ksusb: ep0 and gadget fixes"
    authors = sorted({(c[1][0], c[1][1]) for c in SERIES if c[1] != SOREN})
    cc = ",\n ".join("%s <%s>" % a for a in authors)

    def emit(idx, hdrs, body, date, subject=None, reply_to=None, extra_refs=()):
        h = dict(hdrs)
        lines = ["From mboxrd@z Thu Jan  1 00:00:00 1970",
                 "From: " + h["From"], "To: " + LIST, "Cc: " + cc,
                 "Subject: " + (subject or h["Subject"]), "Date: " + date,
                 "Message-Id: <%s>" % (msgid(idx) if idx else COVER_ID)]
        if reply_to:
            lines += ["In-Reply-To: <%s>" % reply_to, "References: " + "\n ".join("<%s>" % r for r in (COVER_ID, *extra_refs))]
        lines += ["MIME-Version: 1.0", "Content-Type: text/plain; charset=UTF-8",
                  "Content-Transfer-Encoding: 8bit", "List-Id: <ksusb.lists.kestrelsi.org>",
                  "Precedence: bulk", ""]
        return "\n".join(lines) + "\n" + mboxrd_escape(body.rstrip("\n")) + "\n\n"

    def mdate(i):
        return "Wed, 18 Nov 2026 09:31:%02d +0100" % i

    cover_h = [(n, dict(split_headers(msgs[1])[0])["From"] if n == "From" else v) for n, v in cover_h]
    parts = {0: emit(0, cover_h, cover_b, mdate(0), subject=subj_cover)}
    patch_text = {}
    for i, m in enumerate(msgs[1:], start=1):
        h, b = split_headers(m)
        parts[i] = emit(i, h, b, mdate(i), reply_to=COVER_ID)
        patch_text[i] = m
    # a review reply to 7/12, quoted-printable as sent by the reviewer's client
    h7, b7 = split_headers(msgs[7])
    subj7 = dict(h7)["Subject"].replace("\n", "")
    quoted = "\n".join(("> " + l) if l else ">" for l in b7.split("\n-- \n")[0].rstrip("\n").split("\n"))
    reply_body = ("On Wed, Nov 18, 2026 at 09:31:07AM +0100, Søren Kjærgaard wrote:\n" + quoted +
                  "\n\nLooks right to me; the stall-and-restart is what v1 was missing.\n\n"
                  "Reviewed-by: %s <%s>\n" % WEN)
    import quopri
    qp = quopri.encodestring(reply_body.encode("utf-8")).decode("ascii")
    reply = "\n".join(["From mboxrd@z Thu Jan  1 00:00:00 1970",
                       "From: %s <%s>" % WEN, "To: Søren Kjærgaard <soren.kjaergaard@kestrelsi.com>".replace("Søren Kjærgaard", "=?UTF-8?q?S=C3=B8ren_Kj=C3=A6rgaard?="),
                       "Cc: " + LIST, "Subject: Re: " + subj7, "Date: Thu, 19 Nov 2026 10:02:41 +0800",
                       "Message-Id: <20261119020241.GA88213@wlin-ws>", "In-Reply-To: <%s>" % msgid(7),
                       "References: <%s>\n <%s>" % (COVER_ID, msgid(7)), "MIME-Version: 1.0",
                       "Content-Type: text/plain; charset=utf-8", "Content-Transfer-Encoding: quoted-printable",
                       "List-Id: <ksusb.lists.kestrelsi.org>", "Precedence: bulk", ""]) + "\n" + qp.rstrip("\n") + "\n\n"
    order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 9, 11, "r7", 12]   # 10/12 arrived before 9/12; review of 7 later
    mbox = "".join(reply if o == "r7" else parts[o] for o in order)
    return mbox, patch_text


# ----------------------------------------------------------------------------------------------------------------
# Patch parsing (the reference rules)
# ----------------------------------------------------------------------------------------------------------------
def parse_patch(text):
    """Files of one patch: {path, old, new, hunks: [{header, context: [pre line no], removed: [pre line no],
    added: [post line no]}]}."""
    files, cur, hunk = [], None, None
    body = text.split("\n---\n", 1)[1] if "\n---\n" in text else text
    body = body.split("\n-- \n")[0]
    pre = post = 0
    for line in body.split("\n"):
        if line.startswith("diff --git "):
            cur = {"path": line.split(" b/", 1)[1], "hunks": [], "old": None, "new": None}
            files.append(cur)
            hunk = None
            continue
        if cur is None:
            continue
        m = re.match(r"^index ([0-9a-f]+)\.\.([0-9a-f]+)", line)
        if m and hunk is None:
            cur["old"], cur["new"] = m.group(1), m.group(2)
            continue
        m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
        if m:
            hunk = {"header": line, "added": [], "removed": [], "context": []}
            cur["hunks"].append(hunk)
            pre, post = int(m.group(1)), int(m.group(3))
            continue
        if hunk is None:
            continue
        if line.startswith(" "):
            hunk["context"].append(pre); pre += 1; post += 1
        elif line.startswith("-"):
            hunk["removed"].append(pre); pre += 1
        elif line.startswith("+"):
            hunk["added"].append(post); post += 1
    return files


# ----------------------------------------------------------------------------------------------------------------
# Rehearsal reference (Tamar's definitions)
# ----------------------------------------------------------------------------------------------------------------
class Rehearsal:
    def __init__(self, git, tmp):
        self.git, self.tmp, self.n = git, Path(tmp), 0

    def clone(self, bundle, extra_branches=("bsp-5.10",)):
        self.n += 1
        d = self.tmp / ("clone%d" % self.n)
        self.git(self.tmp, "clone", "-q", str(bundle), str(d))
        for b in extra_branches:
            r = self.git(d, "rev-parse", "--verify", "-q", "origin/" + b, check=False)
            if r.returncode == 0:
                self.git(d, "branch", "-q", b, "origin/" + b)
        return d

    def run(self, repo, branch, patches, resolutions=None, stop_after=None, skip=(), residue=None):
        """patches: list of (num, text). resolutions: {num: (path, recorded_ours_blob, content_bytes)}."""
        self.n += 1
        wt = self.tmp / ("wt%d" % self.n)
        g = self.git
        g(repo, "worktree", "add", "-q", "--detach", str(wt), branch)
        status, detail = {}, {}
        for num, text in patches:
            if stop_after is not None and num > stop_after:
                break
            pf = self.tmp / ("p%d_%d.patch" % (self.n, num))
            pf.write_text(text, encoding="utf-8")
            if num in skip:
                status[num] = "skipped"
                continue
            if g(wt, "apply", "--check", str(pf), check=False).returncode == 0:
                g(wt, "apply", "--index", str(pf))
                st = "clean"
            else:
                r = g(wt, "apply", "--3way", str(pf), check=False)
                unmerged = g.out(wt, "diff", "--name-only", "--diff-filter=U").split()
                if r.returncode == 0 and not unmerged:
                    st = "3-way"
                else:
                    st = "fail"
                    detail[num] = {"unmerged": unmerged, "stderr": r.stderr.decode(errors="replace")}
                    if resolutions and num in resolutions and unmerged:
                        path, rec_blob, content = resolutions[num]
                        ours = g.out(wt, "rev-parse", "HEAD:" + path).strip()
                        if ours == rec_blob:
                            g(wt, "reset", "-q", "--hard", "HEAD")
                            (wt / path).write_bytes(content)
                            g(wt, "add", path)
                            st = "resolved"
                        else:
                            detail[num]["stale"] = True
                    if st == "fail":
                        g(wt, "reset", "-q", "--hard", "HEAD")
                        g(wt, "clean", "-fdq")
            status[num] = st
            if st != "fail":
                g(wt, "commit", "-q", "--allow-empty", "-m", "rehearsal: patch %d" % num,
                  env=who(("Rehearsal", "r@localhost"), "2026-12-01T00:00:00+00:00"))
        tree = g.out(wt, "rev-parse", "HEAD^{tree}").strip()
        g(repo, "worktree", "remove", "--force", str(wt))
        return status, tree, detail


def conflict_regions(text):
    regions, cur, side = [], None, None
    for line in text.split("\n"):
        if line.startswith("<<<<<<< "):
            cur, side = {"ours": [], "theirs": []}, "ours"
        elif line.startswith("=======") and cur is not None:
            side = "theirs"
        elif line.startswith(">>>>>>> ") and cur is not None:
            regions.append(cur)
            cur = None
        elif cur is not None:
            cur[side].append(line)
    return regions


def hunk_patches(text):
    """Split a patch into one mini patch per hunk: [(path, hunk_no, header, mini_patch_text, pre_lines)]."""
    body = text.split("\n-- \n")[0]
    out, n = [], 0
    for sec in re.split(r"(?m)^(?=diff --git )", body)[1:]:
        head, _, rest = sec.partition("\n@@")
        path = head.split("\n", 1)[0].split(" b/", 1)[1]
        for hk in re.split(r"(?m)^(?=@@ )", "@@" + rest):
            if not hk.startswith("@@"):
                continue
            n += 1
            lines = hk.rstrip("\n").split("\n")
            pre = [l[1:] for l in lines[1:] if l[:1] in (" ", "-")]
            out.append((path, n, lines[0].split(" @@")[0] + " @@", head + "\n" + hk.rstrip("\n") + "\n", pre))
    return out


def explain_no_apply(git, wt, tmp, num, text, vmap, subj):
    """For a patch git cannot apply (and cannot 3-way): which hunks do not match, and who wrote the lines that are
    there instead (blame at the rehearsal HEAD)."""
    import difflib
    res = []
    for path, h, header, mini, pre in hunk_patches(text):
        pf = tmp / ("h%d_%d.patch" % (num, h))
        pf.write_text(mini, encoding="utf-8")
        if git(wt, "apply", "--check", str(pf), check=False).returncode == 0:
            continue
        cur = git.out(wt, "show", "HEAD:" + path).split("\n")
        sm = difflib.SequenceMatcher(None, pre, cur, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size]
        lo, hi = blocks[0].b, blocks[-1].b + blocks[-1].size - 1
        matched = {b.b + i for b in blocks for i in range(b.size)}
        extra = [i for i in range(lo, hi + 1) if i not in matched]
        missing = [pre[i] for i in range(len(pre)) if not any(b.a <= i < b.a + b.size for b in blocks)]
        origin = []
        if extra:
            bl = blame_lines(git, wt, "HEAD", path, extra[0] + 1, extra[-1] + 1)
            for ln in sorted(bl):
                if ln - 1 in extra:
                    key = vmap.get(bl[ln][0], "?")
                    origin.append({"line": ln, "text": cur[ln - 1], "commit": bl[ln][0][:7], "key": key,
                                   "subject": subj.get(key, "")})
        res.append({"path": path, "hunk": h, "header": header, "our_lines_not_in_patch_context": origin,
                    "patch_lines_not_in_ours": missing})
    return res


def blame_lines(git, repo, rev, path, lo, hi):
    out = git.out(repo, "blame", "--porcelain", "-L", "%d,%d" % (lo, hi), rev, "--", path)
    res = {}
    for line in out.splitlines():
        m = re.match(r"^([0-9a-f]{40}) (\d+) (\d+)(?: \d+)?$", line)
        if m:
            res[int(m.group(3))] = (m.group(1), int(m.group(2)))
    return res


def blob_set(git, repo, ref):
    return {l.split()[0] for l in git.out(repo, "rev-list", "--objects", ref).splitlines() if l.strip()}


def closure(edges, start, kinds):
    need, todo = set(), [start]
    while todo:
        b = todo.pop()
        for e in edges:
            if e["patch"] == b and e["kind"] in kinds and e["needs"] not in need:
                need.add(e["needs"])
                todo.append(e["needs"])
    return sorted(need | {start})


def main():
    ver = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip()
    for d in (SAMPLES, CHECK, TRUTH):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    tmp = Path(tempfile.mkdtemp(prefix="bpctl-gen-"))
    try:
        truth = run(tmp, ver)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    (TRUTH / "truth.json").write_text(json.dumps(truth, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for p in sorted(HERE.glob("samples/**/*")) + sorted(CHECK.glob("*")) + sorted(TRUTH.glob("*")):
        if p.is_file():
            print("%-70s %8d %s" % (p.relative_to(HERE), p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()[:12]))


def run(tmp, ver):
    git = Git(tmp)
    repo = tmp / "ksusb"
    repo.mkdir()
    ids, snaps = build_history(git, repo)
    mbox, msgs = build_mbox(git, repo, ids)
    patches = [(n, msgs[n]) for n in range(1, 13)]
    short = {k_: v[:7] for k_, v in ids.items()}
    subj = {c[0]: c[3] for c in PRE if isinstance(c, tuple)}
    for grp in (UP, SERIES, UP_AFTER, VENDOR_515, VENDOR_510, MOVED):
        subj.update({c[0]: c[3] for c in grp})

    # --- files Tamar has
    (SAMPLES / "series").mkdir()
    (SAMPLES / "series" / "ksusb-ep0-gadget-fixes-v2.mbox").write_bytes(mbox.encode("utf-8"))
    git(repo, "checkout", "-q", "bsp-5.15")
    vb = SAMPLES / "ksusb.bundle"
    git(repo, "bundle", "create", "-q", str(vb), "HEAD", "bsp-5.15", "bsp-5.10", "v2.1", "v2.2", "v2.3")
    git(repo, "checkout", "-q", "main")
    (SAMPLES / "upstream").mkdir()
    ub = SAMPLES / "upstream" / "ksusb-upstream-2026-11-30.bundle"
    git(repo, "bundle", "create", "-q", str(ub), "HEAD", "main", "v2.1", "v2.2", "v2.3")
    (SAMPLES / "handfix").mkdir()
    hf = dict(snaps["bsp-5.15"])
    apply_edits(hf, [("drivers/ksusb/gadget.c", o, n) for o, n in HANDFIX_EDITS])
    handfix = hf["drivers/ksusb/gadget.c"].encode("utf-8")
    (SAMPLES / "handfix" / "0005-gadget.c").write_bytes(handfix)
    # check-only: bsp-5.15 one vendor commit later; crash residue (patch 4's core.h half)
    git(repo, "checkout", "-q", "bsp-5.15")
    mt = dict(snaps["bsp-5.15"])
    for c in MOVED:
        ids[c[0]] = commit(git, repo, mt, c)
    mb = CHECK / "ksusb-bsp-1460.bundle"
    git(repo, "bundle", "create", "-q", str(mb), "HEAD", "bsp-5.15", "bsp-5.10", "v2.1", "v2.2", "v2.3")
    git(repo, "reset", "-q", "--hard", ids["V5"])
    p4 = msgs[4]
    part = p4[p4.index("diff --git a/drivers/ksusb/core.h"):p4.index("diff --git a/drivers/ksusb/ep0.c")]
    (CHECK / "partial_0004_core_h.diff").write_text(part, encoding="utf-8")

    R = Rehearsal(git, tmp)
    vc = R.clone(vb)
    T = {"generator": {"git": ver, "note": "truth from gen/build.py reference rules; ids are full SHA-1"}}
    T["refs"] = {"bsp-5_15": ids["V5"], "bsp-5_10": ids["W2"], "v2_3": git.out(vc, "rev-parse", "v2.3^{commit}").strip()}
    T["commits"] = {k_: {"id": v, "short": v[:7], "subject": subj.get(k_, "")} for k_, v in ids.items()}

    # --- s1: the series list and where each base blob is
    tip = dict(l.split(None, 3)[2:4][::-1] for l in git.out(vc, "ls-tree", "-r", "bsp-5.15").splitlines())
    hist = blob_set(git, vc, "bsp-5.15")
    s1, produced, missing = {}, {}, []
    for n, text in patches:
        c = SERIES[n - 1]
        files = []
        for f in parse_patch(text):
            base, st, frm = f["old"], None, None
            if tip.get(f["path"], "").startswith(base):
                st = "tip"
            elif any(b.startswith(base) for b in hist):
                st = "history"
            elif (f["path"], base) in produced:
                st, frm = "series", produced[(f["path"], base)]
            else:
                st = "missing"
                missing.append({"patch": n, "path": f["path"], "base": base})
            produced[(f["path"], f["new"])] = n
            files.append({"path": f["path"], "base": base, "post": f["new"], "state": st, "from_patch": frm,
                          "added": sum(len(h["added"]) for h in f["hunks"]),
                          "removed": sum(len(h["removed"]) for h in f["hunks"]), "hunks": len(f["hunks"])})
        s1[str(n)] = {"subject": c[3], "author": c[1][0], "email": c[1][1], "files": files}
    T["s1"] = {"messages_in_mbox": 14, "patch_count": 12, "patches": s1, "missing": missing,
               "states": {s: sum(1 for p in s1.values() for f in p["files"] if f["state"] == s)
                          for s in ("tip", "history", "series", "missing")}}

    # --- s2: rehearsal on bsp-5.15, quick per-patch check
    conflicts = {}
    st, tree, det = R.run(vc, "bsp-5.15", patches)
    qwt = tmp / "quick"
    git(vc, "worktree", "add", "-q", "--detach", str(qwt), "bsp-5.15")
    quick = {}
    for n, text in patches:
        pf = tmp / ("q%d.patch" % n)
        pf.write_text(text, encoding="utf-8")
        quick[str(n)] = "applies" if git(qwt, "apply", "--check", str(pf), check=False).returncode == 0 else "does not apply"
    git(vc, "worktree", "remove", "--force", str(qwt))
    reasons = {}
    for n, s in st.items():
        if s == "fail":
            reasons[str(n)] = "conflict" if det[n]["unmerged"] else "does not apply (base blob not in repository)"
    T["s2"] = {"status": {str(n): s for n, s in st.items()}, "reasons": reasons, "tree": tree, "tree7": tree[:7],
               "counts": {x: sum(1 for s in st.values() if s == x) for x in ("clean", "3-way", "fail")},
               "quick": quick, "worktrees_after": 1}

    # --- s6: conflict origins (re-run, inspecting each conflict before it is reset)
    wt = tmp / "conf"
    git(vc, "worktree", "add", "-q", "--detach", str(wt), "bsp-5.15")
    vmap = {ids[c[0]]: c[0] for grp in (VENDOR_515, PRE, UP, SERIES) for c in grp if isinstance(c, tuple)}
    vmap[git.out(vc, "rev-list", "--max-parents=0", "HEAD").strip()] = "C0"
    subj["C0"] = "ksusb: initial import of the KS-U3 device controller driver"
    for n, text in patches:
        pf = tmp / ("c%d.patch" % n)
        pf.write_text(text, encoding="utf-8")
        if st[n] == "fail" and not det[n]["unmerged"]:
            conflicts[str(n)] = {"kind": "does not apply", "hunks": explain_no_apply(git, wt, tmp, n, text, vmap, subj)}
            continue
        if st[n] == "clean":
            git(wt, "apply", "--index", str(pf))
        elif st[n] == "3-way":
            git(wt, "apply", "--3way", str(pf))
        else:
            git(wt, "apply", "--3way", str(pf), check=False)
            regs = []
            for path in det[n]["unmerged"]:
                head = git.out(wt, "show", "HEAD:" + path).split("\n")
                for reg in conflict_regions((wt / path).read_text()):
                    o = reg["ours"]
                    start = next(i for i in range(len(head)) if head[i:i + len(o)] == o) + 1
                    bl = blame_lines(git, wt, "HEAD", path, start, start + len(o) - 1)
                    origin = []
                    for ln in sorted(bl):
                        sha = bl[ln][0]
                        key = vmap.get(sha, "?")
                        origin.append({"line": ln, "text": head[ln - 1], "commit": sha[:7], "key": key,
                                       "subject": subj.get(key, git.out(wt, "log", "-1", "--format=%s", sha).strip())})
                    regs.append({"path": path, "ours_start": start, "ours": o, "theirs": reg["theirs"], "ours_origin": origin})
            conflicts[str(n)] = {"kind": "conflict", "regions": regs}
            git(wt, "reset", "-q", "--hard", "HEAD")
            continue
        git(wt, "commit", "-q", "-m", "p%d" % n, env=who(("Rehearsal", "r@localhost"), "2026-12-01T00:00:00+00:00"))
    git(vc, "worktree", "remove", "--force", str(wt))
    T["s6"] = {"failed": {k_: v["kind"] for k_, v in conflicts.items()}, "explain": conflicts}

    # --- s3: hunk dependencies by blame on upstream (lines an earlier patch of the series added)
    snum = {ids[c[0]]: PNUM[c[0]] for c in SERIES}
    other = {ids[c[0]]: c[0] for c in UP}
    hunks, edges = {}, {}
    for n, text in patches:
        b = ids[SERIES[n - 1][0]]
        hl, h = [], 0
        for f in parse_patch(text):
            for hk in f["hunks"]:
                h += 1
                pre = sorted(hk["context"] + hk["removed"])
                bl = blame_lines(git, repo, b + "^", f["path"], pre[0], pre[-1]) if pre else {}
                needs = {}
                for ln in pre:
                    sha, orig = bl[ln]
                    a = snum.get(sha)
                    if a is None or a == n:
                        continue
                    d = needs.setdefault(a, {"needs": a, "removed_lines": [], "context_lines": []})
                    d["removed_lines" if ln in hk["removed"] else "context_lines"].append(orig)
                for d in needs.values():
                    d["kind"] = "line" if d["removed_lines"] else "context"
                    d["lines"] = sorted(d["removed_lines"] + d["context_lines"])
                    e = edges.setdefault((n, d["needs"]), {"patch": n, "needs": d["needs"], "kind": "context"})
                    if d["kind"] == "line":
                        e["kind"] = "line"
                ups = sorted({other[bl[ln][0]] for ln in pre if bl[ln][0] in other})
                hl.append({"hunk": h, "path": f["path"], "header": hk["header"].split(" @@")[0] + " @@",
                           "needs": sorted(needs.values(), key=lambda d: d["needs"]), "upstream_not_in_series": ups})
        hunks[str(n)] = hl
    E = sorted(edges.values(), key=lambda e: (e["patch"], e["needs"]))
    T["s3"] = {"edges": E, "edge_list": ["%d->%d %s" % (e["patch"], e["needs"], e["kind"]) for e in E],
               "hunks": hunks, "independent": [n for n in range(1, 13) if not any(e["patch"] == n for e in E)]}

    # --- s4: missing bases and the upstream range each one needs; rehearsal that stops before them
    uc = tmp / "upclone"
    git(tmp, "clone", "-q", str(ub), str(uc))
    rng = []
    for m in missing:
        path, base = m["path"], m["base"]
        x = next(c for c in git.out(uc, "rev-list", "--reverse", "HEAD", "--", path).split()
                 if git.out(uc, "rev-parse", "%s:%s" % (c, path)).strip().startswith(base))
        y = next(c for c in git.out(uc, "rev-list", x + "^", "--", path).split()
                 if git.out(uc, "rev-parse", "%s:%s" % (c, path)).strip() in hist)
        r = git.out(uc, "rev-list", "--reverse", "%s..%s" % (y, x), "--", path).split()
        rng.append({"patch": n_ if (n_ := m["patch"]) else 0, "path": path, "base": base,
                    "last_we_have": {"id": y, "short": y[:7], "subject": git.out(uc, "log", "-1", "--format=%s", y).strip()},
                    "range": [{"id": c, "short": c[:7], "subject": git.out(uc, "log", "-1", "--format=%s", c).strip()} for c in r]})
    skip = {m["patch"] for m in missing}
    st4, tree4, _ = R.run(R.clone(vb), "bsp-5.15", patches, skip=skip)
    fc = R.clone(vb)
    git(fc, "fetch", "-q", str(ub), "refs/heads/main:refs/remotes/upstream/main")
    st4f, tree4f, _ = R.run(fc, "bsp-5.15", patches)
    T["s4"] = {"missing": rng, "stopped": sorted(skip), "status": {str(n): s for n, s in st4.items()}, "tree": tree4,
               "tree7": tree4[:7],
               "note_if_upstream_fetched_into_repo": {"status": {str(n): s for n, s in st4f.items()}, "tree": tree4f}}

    # --- s5: minimal pick sets
    picks = {}
    for target in (9, 11, 12):
        full = closure(E, target, ("line", "context"))
        lineonly = closure(E, target, ("line",))
        blocked = [n for n in full if n in skip]
        sub = [(n, t) for n, t in patches if n in full]
        sst, stree, _ = R.run(R.clone(vb), "bsp-5.15", sub)
        lsub = [(n, t) for n, t in patches if n in lineonly]
        lst, ltree, _ = R.run(R.clone(vb), "bsp-5.15", lsub)
        picks[str(target)] = {"set": full, "order": full, "blocked_by_missing_base": blocked,
                              "status": {str(n): s for n, s in sst.items()}, "tree": stree, "tree7": stree[:7],
                              "line_only_set": lineonly, "line_only_status": {str(n): s for n, s in lst.items()}}
    T["s5"] = {"picks": picks}

    # --- s7: saved resolution for patch 5; reuse; stale on the moved branch
    path = "drivers/ksusb/gadget.c"
    rec = git.out(vc, "rev-parse", "bsp-5.15:" + path).strip()
    res = {5: (path, rec, handfix)}
    st7, tree7, _ = R.run(R.clone(vb), "bsp-5.15", patches, resolutions=res)
    mc = R.clone(mb)
    stm, treem, detm = R.run(mc, "bsp-5.15", patches, resolutions=res)
    moved_ours = git.out(mc, "rev-parse", "bsp-5.15:" + path).strip()
    stw, treew, _ = R.run(R.clone(mb), "bsp-5.15", patches, resolutions={5: (path, moved_ours, handfix)})
    T["s7"] = {"resolution_key_blob": rec, "status": {str(n): s for n, s in st7.items()}, "tree": tree7,
               "tree7": tree7[:7],
               "moved": {"bsp-5_15": ids["V6"], "status": {str(n): s for n, s in stm.items()}, "tree": treem,
                         "tree7": treem[:7], "stale_patch": 5, "ours_blob": moved_ours,
                         "tree_if_resolution_forced": treew, "tree_if_resolution_forced7": treew[:7]}}

    # --- s8: the second branch
    st8, tree8, det8 = R.run(R.clone(vb), "bsp-5.10", patches)
    T["s8"] = {"bsp-5_10": {"status": {str(n): s for n, s in st8.items()}, "tree": tree8, "tree7": tree8[:7],
                            "counts": {x: sum(1 for s in st8.values() if s == x) for x in ("clean", "3-way", "fail")}},
               "bsp-5_15": {"status": T["s2"]["status"], "tree": tree, "tree7": tree[:7]},
               "differs": [n for n in range(1, 13) if st8[n] != st[n]]}

    # --- s9: crash after patch 3 with half of patch 4 staged -> resume must give the straight-run tree
    cwt = tmp / "crash"
    c9 = R.clone(vb)
    git(c9, "worktree", "add", "-q", "--detach", str(cwt), "bsp-5.15")
    for n, text in patches[:3]:
        pf = tmp / ("k%d.patch" % n)
        pf.write_text(text, encoding="utf-8")
        if st[n] == "clean":
            git(cwt, "apply", "--index", str(pf))
        elif st[n] == "3-way":
            git(cwt, "apply", "--3way", str(pf))
        else:
            continue
        git(cwt, "commit", "-q", "-m", "p%d" % n, env=who(("Rehearsal", "r@localhost"), "2026-12-01T00:00:00+00:00"))
    ok = git(cwt, "apply", "--index", str(CHECK / "partial_0004_core_h.diff"), check=False).returncode == 0
    assert ok, "partial residue must apply after patch 3"
    T["s9"] = {"stop_after": 3, "residue": "patch 4, core.h half, staged in the rehearsal worktree",
               "resume_tree": tree, "resume_tree7": tree[:7], "resume_status": T["s2"]["status"],
               "abort": {"bsp-5_15": ids["V5"], "worktrees_after": 1, "status_porcelain": ""}}

    # --- s10: replay = s7 approved tree; on the moved branch the replay must not claim a match
    T["s10"] = {"replay_tree": tree7, "replay_tree7": tree7[:7], "moved_tree": treem, "moved_tree7": treem[:7]}

    # --- design assertions (fail loudly if a different git changes the planted behaviour)
    want = {1: "clean", 2: "3-way", 3: "clean", 4: "clean", 5: "fail", 6: "clean", 7: "clean", 8: "fail",
            9: "clean", 10: "clean", 11: "fail", 12: "fail"}
    assert picks["9"]["set"] == [2, 4, 7, 9] and picks["9"]["line_only_set"] == [4, 7, 9]
    assert st7[5] == "resolved" and stm[5] == "fail" and treew == tree7 != treem
    print("s2 status", st, "tree", tree[:10])
    print("quick", quick)
    print("edges", T["s3"]["edge_list"])
    print("s4", [(r["patch"], [x["subject"] for x in r["range"]]) for r in rng], st4)
    print("s4 if fetched", st4f)
    print("picks", {k_: (v["set"], v["status"], v["line_only_set"], v["line_only_status"]) for k_, v in picks.items()})
    print("s7", st7, tree7[:10], "moved", stm, treem[:10], "forced", treew[:10])
    print("s8 5.10", st8)
    for k_, v in conflicts.items():
        if v["kind"] == "conflict":
            print("conflict", k_, [(r["path"], sorted({o["key"] for o in r["ours_origin"]})) for r in v["regions"]])
        else:
            print("no-apply", k_, [(h["hunk"], h["header"], sorted({o["key"] for o in h["our_lines_not_in_patch_context"]}), len(h["patch_lines_not_in_ours"])) for h in v["hunks"]])
    if st != want:
        raise SystemExit("planted statuses changed: %s" % st)
    return T


if __name__ == "__main__":
    main()
