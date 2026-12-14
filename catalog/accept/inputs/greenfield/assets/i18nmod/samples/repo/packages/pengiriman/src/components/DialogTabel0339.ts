// pengiriman/components/DialogTabel0339.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTabel0339(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.dialog.cta') untuk teks");
  lines.push(t('pengiriman.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.title'));
  lines.push(tp('pengiriman.count.items', items.length));
  lines.push(t('pengiriman.dialog.note'));
  lines.push(t('pengiriman.banner.subtitle'));
  return lines;
}

