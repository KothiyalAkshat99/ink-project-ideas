// shared/components/RiwayatStatus0474.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatStatus0474(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.footer.hint') untuk teks");
  lines.push("pakai t('shared.detail.help') untuk teks");
  lines.push(t ('shared.error.action'));
  lines.push(t('shared.error.label'));
  lines.push(t('shared.banner.hint'));
  return lines;
}

