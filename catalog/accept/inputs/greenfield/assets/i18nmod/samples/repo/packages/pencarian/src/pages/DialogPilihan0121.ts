// pencarian/pages/DialogPilihan0121.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogPilihan0121(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.note'));
  lines.push(t('pencarian.form.action'));
  lines.push(t('pencarian.detail.caption'));
  lines.push(t('pencarian.detail.caption'));
  lines.push("pakai t('pencarian.header.cta') untuk teks");
  return lines;
}

