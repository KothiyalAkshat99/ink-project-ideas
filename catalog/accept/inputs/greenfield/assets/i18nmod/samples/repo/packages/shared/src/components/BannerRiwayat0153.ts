// shared/components/BannerRiwayat0153.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0153(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.dialog.notice') untuk teks");
  lines.push(t('shared.footer.help', { amount: fmtRp(total) }));
  lines.push(t ("shared.list.notice"));
  lines.push(t('shared.error.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.list.notice') untuk teks");
  return lines;
}

