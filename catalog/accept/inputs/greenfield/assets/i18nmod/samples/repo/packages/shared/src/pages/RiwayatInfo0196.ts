// shared/pages/RiwayatInfo0196.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatInfo0196(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.action'));
  lines.push(t('shared.detail.cta'));
  lines.push(tp('shared.count.vouchers', items.length));
  lines.push(t('shared.banner.note'));
  lines.push(t("shared.list.action"));
  lines.push("pakai t('shared.summary.action') untuk teks");
  return lines;
}

