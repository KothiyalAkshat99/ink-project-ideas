// ulasan/components/DialogCatatan0306.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogCatatan0306(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.empty.action') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.header.hint'));
  lines.push(t('ulasan.header.label'));
  lines.push("pakai t('ulasan.dialog.cta') untuk teks");
  return lines;
}

