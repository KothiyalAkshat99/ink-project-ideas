// SPDX-License-Identifier: GPL-2.0-only
/*
 * gadget.c - Kestrel KS-U3 gadget API glue and non-control endpoints
 *
 * Copyright (C) 2023-2025 Kestrel Silicon Oy
 */

#include <linux/delay.h>
#include <linux/dma-mapping.h>
#include <linux/iopoll.h>
#include <linux/list.h>
#include <linux/slab.h>
#include <linux/spinlock.h>
#include <linux/usb/gadget.h>

#include "core.h"
#include "trace.h"

#define to_ksusb_ep(e)          container_of(e, struct ksusb_ep, ep)
#define to_ksusb_request(r)     container_of(r, struct ksusb_request, req)

/* 200 ms, not upstream's 100 ms: KG-310 hubs, BSP-1442 */
#define KSUSB_EP_STOP_TIMEOUT_US        200000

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

	dev_err(ks->dev, "%s: command %02x timed out\n", dep->name, cmd);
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
	u32 reg;
	int ret;

	ret = ksusb_send_ep_cmd(dep, KSUSB_DEPCMD_STOP, 0);
	if (ret)
		return ret;

	ret = readl_poll_timeout_atomic(ks->regs + KSUSB_DEPSTS(dep->number), reg,
					!(reg & KSUSB_DEPCMD_ACTIVE), 20,
					KSUSB_EP_STOP_TIMEOUT_US);
	if (ret)
		dev_err(ks->dev, "%s: endpoint stop timed out\n", dep->name);
	return ret;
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

	dev_dbg(ks->dev, "%s: enabled, type %u maxp %u\n", dep->name,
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
	/* KG-310 hub resets: mask device events until the next connect */
	ksusb_writel(ks, KSUSB_DEVTEN, 0);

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
