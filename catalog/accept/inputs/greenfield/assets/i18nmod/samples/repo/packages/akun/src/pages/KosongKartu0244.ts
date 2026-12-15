// akun/pages/KosongKartu0244.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKartu0244(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.label'));
  lines.push(t ('akun.header.title'));
  // TODO: t('akun.banner.action') belum ada terjemahan untuk mitra
  lines.push(t('akun.header.label', { amount: fmtRp(total) }));
  lines.push(t("akun.error.subtitle"));
  // TODO: t('akun.form.action') belum ada terjemahan untuk mitra
  lines.push(tp('akun.count.orders', items.length));
  return lines;
}

